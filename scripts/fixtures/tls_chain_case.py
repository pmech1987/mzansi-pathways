# Test fixture for scripts/test_v161_*: builds a throwaway CA chain and a TLS server that forgets its intermediate.
import datetime, os, ssl, socket, threading, http.server, tempfile, ipaddress, sys
sys.path.insert(0, sys.argv[1] + '/scripts')
from cryptography import x509
from cryptography.x509.oid import NameOID, AuthorityInformationAccessOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
import tls_repair as T

def key(): return ec.generate_private_key(ec.SECP256R1())
def name(cn): return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])
now = datetime.datetime.now(datetime.timezone.utc)
def cert(subj, pub, iss, isskey, ca, aia=None, san=False):
    b = (x509.CertificateBuilder().subject_name(subj).issuer_name(iss).public_key(pub).serial_number(x509.random_serial_number())
         .not_valid_before(now - datetime.timedelta(days=1)).not_valid_after(now + datetime.timedelta(days=30))
         .add_extension(x509.BasicConstraints(ca=ca, path_length=None), critical=True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(pub), critical=False)
         .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(isskey.public_key()), critical=False))
    if aia: b = b.add_extension(x509.AuthorityInformationAccess([x509.AccessDescription(AuthorityInformationAccessOID.CA_ISSUERS, x509.UniformResourceIdentifier(aia))]), critical=False)
    if san: b = b.add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address('127.0.0.1'))]), critical=False)
    if ca: b = b.add_extension(x509.KeyUsage(digital_signature=True, key_cert_sign=True, crl_sign=True, content_commitment=False, key_encipherment=False, data_encipherment=False, key_agreement=False, encipher_only=False, decipher_only=False), critical=True)
    return b.sign(isskey, hashes.SHA256())

rk, ik, lk, fake_k, other_rk = key(), key(), key(), key(), key()
root = cert(name('Test Root'), rk.public_key(), name('Test Root'), rk, True)
other_root = cert(name('Other Root'), other_rk.public_key(), name('Other Root'), other_rk, True)
inter = cert(name('Test Inter'), ik.public_key(), name('Test Root'), rk, True, aia=None)
fake_inter = cert(name('Test Inter'), fake_k.public_key(), name('Test Root'), fake_k, True)  # same name, wrong key
tmp = tempfile.mkdtemp()
serve = {'body': inter.public_bytes(serialization.Encoding.DER)}
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(serve['body'])
    def log_message(self, *a): pass
hs = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=hs.serve_forever, daemon=True).start()
aia = 'http://127.0.0.1:%d/inter.der' % hs.server_address[1]
leaf = cert(name('127.0.0.1'), lk.public_key(), name('Test Inter'), ik, False, aia=aia, san=True)
open(tmp+'/leaf.pem','wb').write(leaf.public_bytes(serialization.Encoding.PEM))
open(tmp+'/leaf.key','wb').write(lk.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
open(tmp+'/root.pem','wb').write(root.public_bytes(serialization.Encoding.PEM))
open(tmp+'/other.pem','wb').write(other_root.public_bytes(serialization.Encoding.PEM))
sctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); sctx.load_cert_chain(tmp+'/leaf.pem', tmp+'/leaf.key')   # leaf only: intermediate "forgotten"
ls = socket.socket(); ls.bind(('127.0.0.1', 0)); ls.listen(8); port = ls.getsockname()[1]
def tls_srv():
    while True:
        c, _ = ls.accept()
        try:
            s = sctx.wrap_socket(c, server_side=True); s.recv(10); s.close()
        except Exception: c.close()
threading.Thread(target=tls_srv, daemon=True).start()

def connect(ctx):
    with socket.create_connection(('127.0.0.1', port), timeout=5) as raw:
        with ctx.wrap_socket(raw, server_hostname='127.0.0.1') as s: s.send(b'hi'); return True

def fresh(): T._CTX_CACHE.clear()
res = {}
try: connect(T.strict_context(cafile=tmp+'/root.pem')); res['plain'] = 'connected?!'
except ssl.SSLCertVerificationError as e: res['plain'] = 'missing_issuer' if T.is_missing_issuer(e) else str(e)
fl = lambda h, p: T.leaf_der(h, p, check_public=False)
ff = lambda u: T.fetch_cert_bytes(u, check_public=False)
fresh(); ctx = T.repaired_context('127.0.0.1', port, fetch_leaf=fl, fetch=ff, cafile=tmp+'/root.pem')
res['repaired'] = connect(ctx) if ctx else 'no ctx'
fresh(); ctx = T.repaired_context('127.0.0.1', port, fetch_leaf=fl, fetch=ff, cafile=tmp+'/other.pem')
try: res['untrusted_root'] = connect(ctx) if ctx else 'no ctx'
except ssl.SSLCertVerificationError: res['untrusted_root'] = 'rejected'
serve['body'] = fake_inter.public_bytes(serialization.Encoding.DER)
fresh(); ctx = T.repaired_context('127.0.0.1', port, fetch_leaf=fl, fetch=ff, cafile=tmp+'/root.pem')
res['forged_intermediate'] = 'rejected' if ctx is None else 'accepted?!'
serve['body'] = b'<html>not a cert</html>'
fresh(); res['garbage'] = 'rejected' if T.repaired_context('127.0.0.1', port, fetch_leaf=fl, fetch=ff, cafile=tmp+'/root.pem') is None else 'accepted?!'
try: T.fetch_cert_bytes(aia); res['private_addr'] = 'fetched?!'
except ValueError: res['private_addr'] = 'refused'
print(res)
