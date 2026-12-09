"""Secrets from <repo>/.env (gitignored). Values go into os.environ and are never printed or logged."""
import os


def load_dotenv():
    """Read KEY=VALUE lines from <repo>/.env into os.environ, without overriding what is already set."""
    from .db import ROOT
    f = ROOT / ".env"
    if not f.exists():
        return
    for line in f.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def secret(*names):
    """First non-empty value among `names` (after loading .env), else None. Case variants are tried too."""
    load_dotenv()
    for n in names:
        for k in (n, n.upper(), n.lower()):
            if os.environ.get(k):
                return os.environ[k]
    return None
