#!/usr/bin/env python3
"""One-command preflight for the AI prospectus reader. Safe: never prints the key, sends one tiny request.

    GEMINI_API_KEY=... python3 scripts/check_ai_key.py          # or ANTHROPIC_API_KEY=...
    python3 scripts/check_ai_key.py --offline                    # no network: only checks configuration

Exit 0 = ready (or intentionally no key: rows stay pending_review). Exit 1 = a key is set but does not work.
In GitHub Actions it runs before the pipeline, so a bad secret is explained in 5 seconds instead of after 90 minutes.
"""
import os, sys, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipeline_extract as X

PROBE = 'Reply with exactly this JSON and nothing else: {"programmes":[]}'
ADVICE = {
    400: 'The provider rejected the request. Usually the key is malformed (stray space/newline when pasted) or the model id is wrong. Re-paste the secret and check MZ_LLM_MODEL.',
    401: 'The key was not accepted. Create a new key at the provider and update the GitHub secret (Settings > Secrets and variables > Actions).',
    403: 'The key is valid but not allowed to use this model or region. Enable billing/the API for the key, or set MZ_LLM_MODEL to a model it can use.',
    404: 'Model not found for this key. Set the repository variable MZ_LLM_MODEL to a model shown in your provider console.',
    429: 'The key works but the quota/rate limit is used up right now. The pipeline paces itself and continues on the next run.',
}


def check(call=None, env=None):
    """Returns (ok, message). `call(prompt)->text` is injectable for tests."""
    env = os.environ if env is None else env
    prov = None
    p = (env.get('MZ_LLM_PROVIDER') or '').strip().lower()
    if p in ('anthropic', 'gemini'):
        prov = p
    elif env.get('ANTHROPIC_API_KEY'):
        prov = 'anthropic'
    elif env.get('GEMINI_API_KEY'):
        prov = 'gemini'
    if not prov:
        return True, 'No AI key configured. That is allowed: rows stay "pending_review" (safe). Add GEMINI_API_KEY (free) or ANTHROPIC_API_KEY to turn the AI reader on.'
    key = env.get('ANTHROPIC_API_KEY' if prov == 'anthropic' else 'GEMINI_API_KEY') or ''
    if not key:
        return False, 'MZ_LLM_PROVIDER=%s but its key secret is empty.' % prov
    if key != key.strip() or any(c in key for c in '\r\n \t"\''):
        return False, 'The %s secret contains whitespace or quotes. Re-paste it without them.' % prov
    model = env.get('MZ_LLM_MODEL') or (X.ANTHROPIC_DEFAULT if prov == 'anthropic' else 'gemini-2.5-flash')
    if call is None:
        raw = X.call_anthropic if prov == 'anthropic' else X.call_gemini
        call = lambda q: raw(q, key, model)
    try:
        txt = call(PROBE)
        if '{' not in txt:
            return False, 'Connected to %s (%s) but the reply was not JSON. Try another model via MZ_LLM_MODEL.' % (prov, model)
        return True, 'AI reader ready: %s / %s answered.' % (prov, model)
    except X.QuotaExhausted:
        return True, 'AI reader reachable (%s / %s). %s' % (prov, model, ADVICE[429])
    except urllib.error.HTTPError as e:
        return False, 'HTTP %d from %s (%s). %s' % (e.code, prov, model, ADVICE.get(e.code, 'Unexpected provider error; try again later.'))
    except Exception as e:
        return False, 'Could not reach %s: %s. Check network access and try again.' % (prov, type(e).__name__)


def main():
    if '--offline' in sys.argv:
        env_ok = bool(os.environ.get('ANTHROPIC_API_KEY') or os.environ.get('GEMINI_API_KEY'))
        print('offline check: key present = %s (value never shown)' % env_ok)
        return 0
    ok, msg = check()
    print(('OK   ' if ok else 'FAIL ') + msg)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
