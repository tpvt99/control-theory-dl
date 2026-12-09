import time
import requests

UA = "paperhub/0.1 (personal research tool)"
_last = {}
_session = requests.Session()   # keep-alive: reuse connections per host (faster, gentler on sites)


def get(url, delay=1.0, stream=False, tries=6, timeout=60, headers=None, **kw):
    """Polite GET: per-host minimum delay; retries on 429/5xx and network timeouts.
    `headers` are added to the User-Agent (use them for API keys, so keys never appear in URLs or errors)."""
    host = url.split("/")[2]
    err = None
    for attempt in range(tries):
        wait = delay - (time.time() - _last.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        _last[host] = time.time()
        try:
            r = _session.get(url, headers={"User-Agent": UA, **(headers or {})}, timeout=timeout, stream=stream, **kw)
        except (requests.ConnectionError, requests.Timeout) as e:
            err = e
            time.sleep(10 * (attempt + 1))
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            err = requests.HTTPError(f"HTTP {r.status_code}")
            time.sleep(10 * (attempt + 1))
            continue
        r.raise_for_status()
        return r
    raise err
