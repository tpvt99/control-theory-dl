"""Daily digest: rank papers added since the last digest against interests.toml, write markdown.

digests/<YYYY>/<YYYY-MM-DD>.md   (committed). The previous digest's `until:` timestamp is the
cutoff, so missed days roll into the next digest. arXiv papers older than BACKFILL_DAYS (by
submission date) are treated as backfill, not news, and are left out."""
import datetime as dt
import json
import re
import tomllib
from collections import Counter

from .db import ROOT

DIGESTS = ROOT / "digests"
BACKFILL_DAYS = 7
NOTES_MARK = "<!-- claude:notes -->"


def load_interests():
    cfg = tomllib.loads((ROOT / "interests.toml").read_text())
    topics = {name: (t["weight"], [re.compile(r"\b" + re.escape(k.lower())) for k in t["keywords"]])
              for name, t in cfg["topics"].items()}
    return topics, cfg.get("categories", {})


def score(p, topics, cat_bonus):
    title = (p["title"] or "").lower()
    abstract = (p["abstract"] or "").lower()
    total, hit = 0.0, []
    for name, (w, pats) in topics.items():
        t = any(pt.search(title) for pt in pats)
        a = min(sum(bool(pt.search(abstract)) for pt in pats), 3)
        s = w * ((2 if t else 0) + 0.5 * a)
        if s:
            total += s
            hit.append(name)
    cats = (p["categories"] or "").split()
    total += sum(cat_bonus.get(c, 0) for c in set(cats))
    return round(total, 1), hit


def last_cutoff():
    files = sorted(DIGESTS.glob("*/*.md"))
    for f in reversed(files):
        m = re.search(r"^until: (\S+)$", f.read_text(), re.M)
        if m:
            return m.group(1)
    return None


def first_sentences(text, n=2, cap=350):
    if not text:
        return ""
    parts = re.split(r"(?<=[.!?])\s+", text)
    s = " ".join(parts[:n])
    return s if len(s) <= cap else s[:cap].rsplit(" ", 1)[0] + "…"


def short_authors(a):
    if not a:
        return ""
    names = [x.strip() for x in a.split(",")]
    return ", ".join(names[:3]) + (" et al." if len(names) > 3 else "")


def build(con, top=30, since=None, today=None):
    today = today or dt.date.today()
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    cutoff = since or last_cutoff() or (now - dt.timedelta(days=1)).isoformat()
    cut_sql = cutoff.replace("T", " ")[:19]          # added_at is "YYYY-MM-DD HH:MM:SS" UTC
    oldest = (today - dt.timedelta(days=BACKFILL_DAYS)).isoformat()
    rows = con.execute("SELECT * FROM papers WHERE added_at > ? AND (source != 'arxiv' OR published >= ?)",
                       (cut_sql, oldest)).fetchall()
    topics, cat_bonus = load_interests()
    scored = []
    for r in rows:
        s, hit = score(r, topics, cat_bonus)
        scored.append((s, hit, r))
    scored.sort(key=lambda x: (-x[0], x[2]["id"]))

    arx = [x for x in scored if x[2]["source"] == "arxiv"]
    ven = [x for x in scored if x[2]["source"] != "arxiv"]
    days = Counter(x[2]["published"][:10] for x in arx)
    health = _health_line()

    L = ["---", f"date: {today}", f"until: {now.isoformat()}", f"since: {cutoff}",
         f"papers: {len(scored)}", "---", "", f"# Daily digest — {today}", ""]
    L.append(f"**New:** {len(arx)} arXiv papers" + (" (by submission date: " + ", ".join(f"{d}: {n}" for d, n in sorted(days.items())) + ")" if days else "")
             + (f", {len(ven)} venue papers" if ven else "") + f"  ·  since {cutoff}")
    L.append(f"**Adapters:** {health}")
    L += _citing_section(cutoff)
    L += ["", f"## Top {min(top, len(arx))} for you (arXiv)", ""]
    for i, (s, hit, r) in enumerate(arx[:top], 1):
        L.append(f"{i}. **{r['title']}** — {short_authors(r['authors'])}  ")
        L.append(f"   `{' '.join((r['categories'] or '').split()[:3])}` · score {s} · {', '.join(hit) or '-'}"
                 f" · [abs]({r['url']}) · [pdf]({r['pdf_url']}) · `{r['id']}`  ")
        L.append(f"   > {first_sentences(r['abstract'])}")
        L.append("")

    if ven:
        # a venue paper whose arXiv copy we already have was seen as an arXiv paper: list it once, not twice
        dup = {x[2]["id"] for x in ven if _arxiv_copy(con, x[2])}
        L += ["## New venue papers", ""]
        if dup:
            L += [f"_{len(dup)} of them are already in the corpus as arXiv papers and are not listed again._", ""]
        by = {}
        for x in ven:
            if x[2]["id"] not in dup:
                by.setdefault((x[2]["venue"], x[2]["year"]), []).append(x)
        for (v, y), xs in sorted(by.items()):
            L.append(f"### {v} {y} — {len(xs)} new, top 15")
            for s, hit, r in xs[:15]:
                L.append(f"- **{r['title']}** — {short_authors(r['authors'])} · score {s} · [link]({r['url']}) · `{r['id']}`")
            L.append("")

    L += ["## Topic counts", "", "| topic | papers |", "|---|---|"]
    counts = {}
    for _, hit, _r in scored:
        for h in hit:
            counts[h] = counts.get(h, 0) + 1
    L += [f"| {k} | {v} |" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])]
    L += ["", "## Claude's notes", "", NOTES_MARK, "_Not written yet — ask Claude for the daily digest._", ""]

    out = DIGESTS / str(today.year) / f"{today}.md"
    k = 2
    while out.exists():
        out = DIGESTS / str(today.year) / f"{today}-{k}.md"
        k += 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L))
    return out, len(arx), len(ven)


def _citing_section(cutoff):
    """New papers citing the watch.toml anchors (from `paperhub cites`), first seen since the cutoff."""
    from . import cites
    if not cites.RECORDS.exists():
        return []
    rows = cites.since(cutoff[:10])
    L = ["", f"## New papers citing watched anchors ({len(rows)})", ""]
    if not rows:
        return L + ["_None since the previous digest (run `paperhub cites` before the digest)._"]
    for r in rows:
        L.append(f"- **{r['title']}** — {short_authors(r['authors'])} · {r['venue'] or '-'} {r['published'] or ''}"
                 f" · [link]({r['url']}) · `{r.get('arxiv') or r['id']}`  ")
        L.append(f"  cites: {'; '.join(r['cites'])}")
    return L


def _arxiv_copy(con, r):
    """The arXiv record of a venue paper (OpenAlex links its arXiv PDF), if we have it."""
    m = re.search(r"arxiv\.org/pdf/([^\s/?#]+?)(v\d+)?$", r["pdf_url"] or "")
    return m and con.execute("SELECT 1 FROM papers WHERE id=?", (f"arxiv:{m.group(1)}",)).fetchone()


def _health_line():
    f = ROOT / "database" / "health.json"
    if not f.exists():
        return "not checked (run `paperhub check`)"
    h = json.loads(f.read_text())
    bad = [k for k, r in h["results"].items() if not r["ok"]]
    return (f"all {len(h['results'])} OK" if not bad else "FAILING: " + ", ".join(bad)) + f" (checked {h['checked_at']})"
