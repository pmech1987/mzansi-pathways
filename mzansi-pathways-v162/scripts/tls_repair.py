"""Repair one common server mistake safely: a site that forgets to send its intermediate certificate.

Browsers quietly fix this by downloading the missing certificate from the address written inside the site's own
certificate (the "CA Issuers" / AIA link). Python does not, so the download fails with
"unable to get local issuer certificate" (this is why univen.ac.za was skipped).

What this module does, and why it stays safe:
  1. Reads the site's certificate (only to find the AIA link; nothing from that connection is trusted).
  2. Downloads the issuer certificate from the AIA link (public addresses only, 64 KB max, short timeout).
  3. Accepts it ONLY if it is a CA certificate, its name matches the site certificate's issuer, and it really signed
     the site certificate (signature checked).
  4. Retries with normal, full verification: the chain must still reach a root the system already trusts, the
     hostname must match, and "partial chain" trust is switched off so the intermediate can never act as a root.
If any step fails, the original error stands. Nothing is ever downloaded without verification."""
import ipaddress, socket, ssl, urllib.parse, urllib.request

try:
    from cryptography import x509
    from cryptography.x509.oid import AuthorityInformationAccessOID, ExtensionOID
    from cryptography.hazmat.primitives.serialization import Encoding, pkcs7
    HAVE_CRYPTO = True
except Exception:  # pragma: no cover - the repair is optional; without it the old behaviour stays
    HAVE_CRYPTO = False

MAX_CERT_BYTES = 64 * 1024
_CTX_CACHE = {}


def is_missing_issuer(exc):
    """True when an error (or its .reason) is the 'unable to get local issuer certificate' verify failure."""
    seen = 0
    while exc is not None and seen < 5:
        if isinstance(exc, ssl.SSLCertVerificationError) and (getattr(exc, 'verify_code', None) == 20 or 'local issuer' in str(exc)):
            return True
        if 'unable to get local issuer certificate' in str(exc):
            return True
        exc = getattr(exc, 'reason', None) if not isinstance(getattr(exc, 'reason', None), str) else None
        seen += 1
    return False


def _public(host, port):
    try:
        addrs = [ipaddress.ip_address(host)]
    except ValueError:
        addrs = [ipaddress.ip_address(ai[4][0].split('%')[0]) for ai in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)]
    return bool(addrs) and all(a.is_global for a in addrs)


def leaf_der(host, port=443, timeout=20, check_public=True):
    """The certificate the server presents (DER). Read only to find the AIA link."""
    if check_public and not _public(host, port):
        raise ValueError('not a public address')
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    with socket.create_connection((host, port), timeout=timeout) as raw:
        with ctx.wrap_socket(raw, server_hostname=host) as s:
            return s.getpeercert(binary_form=True)


def aia_urls(der):
    cert = x509.load_der_x509_certificate(der)
    try:
        ext = cert.extensions.get_extension_for_oid(ExtensionOID.AUTHORITY_INFORMATION_ACCESS).value
    except x509.ExtensionNotFound:
        return []
    out = []
    for d in ext:
        if d.access_method == AuthorityInformationAccessOID.CA_ISSUERS and isinstance(d.access_location, x509.UniformResourceIdentifier):
            u = d.access_location.value
            if urllib.parse.urlsplit(u).scheme in ('http', 'https'):
                out.append(u)
    return out[:3]


def fetch_cert_bytes(url, timeout=15, check_public=True):
    p = urllib.parse.urlsplit(url)
    if p.scheme not in ('http', 'https') or not p.hostname or p.username or p.password:
        raise ValueError('bad AIA link')
    if check_public and not _public(p.hostname, p.port or (443 if p.scheme == 'https' else 80)):
        raise ValueError('AIA link is not a public address')
    req = urllib.request.Request(url, headers={'User-Agent': 'MzansiPathways-ProspectusBot/1.0 (certificate repair)'})
    opener = urllib.request.build_opener(_NoRedirect())
    with opener.open(req, timeout=timeout) as r:
        body = r.read(MAX_CERT_BYTES + 1)
    if len(body) > MAX_CERT_BYTES:
        raise ValueError('certificate file too large')
    return body


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _parse_certs(body):
    for loader in (lambda b: [x509.load_der_x509_certificate(b)],
                   lambda b: x509.load_pem_x509_certificates(b),
                   lambda b: pkcs7.load_der_pkcs7_certificates(b),
                   lambda b: pkcs7.load_pem_pkcs7_certificates(b)):
        try:
            certs = loader(body)
            if certs:
                return certs
        except Exception:
            continue
    return []


def issuer_for(leaf, candidates):
    """The candidate that is a CA, is named as the leaf's issuer, and whose key verifies the leaf's signature."""
    for c in candidates:
        try:
            bc = c.extensions.get_extension_for_oid(ExtensionOID.BASIC_CONSTRAINTS).value
            if not bc.ca:
                continue
        except x509.ExtensionNotFound:
            continue
        if c.subject != leaf.issuer:
            continue
        try:
            leaf.verify_directly_issued_by(c)
        except Exception:
            continue
        return c
    return None


def strict_context(extra_pem=b'', cafile=None):
    """Normal verifying context + extra intermediates, with partial-chain trust OFF (the chain must reach a real root)."""
    ctx = ssl.create_default_context(cafile=cafile)
    if hasattr(ssl, 'VERIFY_X509_PARTIAL_CHAIN'):
        ctx.verify_flags &= ~ssl.VERIFY_X509_PARTIAL_CHAIN
    if extra_pem:
        ctx.load_verify_locations(cadata=extra_pem.decode('ascii'))
    return ctx


def repaired_context(host, port=443, fetch_leaf=leaf_der, fetch=fetch_cert_bytes, cafile=None, hops=2):
    """An SSLContext that can verify `host` despite a missing intermediate, or None if it cannot be repaired safely."""
    if not HAVE_CRYPTO:
        return None
    key = (host, port, cafile)
    if key in _CTX_CACHE:
        return _CTX_CACHE[key]
    try:
        cur = x509.load_der_x509_certificate(fetch_leaf(host, port))
    except Exception:
        return None
    chain = []
    for _ in range(max(1, hops)):
        found = None
        try:
            urls = aia_urls(cur.public_bytes(Encoding.DER))
        except Exception:
            urls = []
        for u in urls:
            try:
                found = issuer_for(cur, _parse_certs(fetch(u)))
            except Exception:
                found = None
            if found is not None:
                break
        if found is None:
            break
        chain.append(found)
        if found.issuer == found.subject:
            break
        cur = found
    if not chain:
        _CTX_CACHE[key] = None
        return None
    pem = b''.join(c.public_bytes(Encoding.PEM) for c in chain if c.issuer != c.subject)
    ctx = strict_context(pem, cafile=cafile) if pem else None
    _CTX_CACHE[key] = ctx
    return ctx
