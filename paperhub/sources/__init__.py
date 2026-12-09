"""Venue adapters. Each module exposes:

    fetch(series, year, params, known=frozenset()) -> iterator of paper dicts
    parse(...)  pure function on downloaded text (offline-testable)
    CHECK = dict(series=..., year=..., params=..., min_papers=...)   live smoke-test reference

`series` is the venues.toml key (e.g. "CVPR"), `params` the edition's table (e.g. {"volume": "v267"}).
`known` = ids already in the DB with an abstract, so adapters that need one request per paper
for abstracts (RSS, JMLR) can skip them.
"""
import html
import re

from . import acl, cvf, ecva, jmlr, nips, openalex, openreview, pmlr, rss

KINDS = {"pmlr": pmlr, "nips": nips, "cvf": cvf, "ecva": ecva, "acl": acl,
         "rss": rss, "jmlr": jmlr, "openreview": openreview, "openalex": openalex}


def clean(s):
    """Strip tags, unescape entities, collapse whitespace."""
    if s is None:
        return None
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split()) or None
