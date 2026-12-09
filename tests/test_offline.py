"""Offline tests: parsers on trimmed real-page snippets, plus date/store/ranking/venue logic.
Run: python3 -m unittest discover -s tests -v
When a live `paperhub check` fails and you fix a parser, add the new page shape here."""
import datetime as dt
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace

from paperhub.sources import acl, cvf, ecva, jmlr, nips, pmlr, rss
from paperhub.sources.arxiv import _parse as arxiv_parse
import xml.etree.ElementTree as ET

PMLR = """<div class="paper">
  <p class="title">Revisiting Character-level Adversarial Attacks for Language Models</p>
  <p class="details">
    <span class="authors">Elias Abad Rocamora,&nbsp;Yongtao Wu,&nbsp;Volkan Cevher</span>;
    <span class="info"><i>Proceedings of the 41st ICML</i>, PMLR 235:1-30</span>
  </p>
  <p class="links">
    [<a href="https://proceedings.mlr.press/v235/abad-rocamora24a.html">abs</a>][<a href="https://raw.githubusercontent.com/mlresearch/v235/main/assets/abad-rocamora24a/abad-rocamora24a.pdf" target="_blank">Download PDF</a>]
  </p>
</div>"""

NIPS = """<li class="conference"><div class="paper-content">
<a title="paper title" href="/paper_files/paper/2024/hash/000f947dcaff8fbffcc3f53a1314f358-Abstract-Conference.html">MicroAdam: Accurate Adaptive Optimization</a>
<span class="paper-authors">Ionut-Vlad Modoranu, Mher Safaryan</span>
</div></li>
<li><div class="paper-content">
<a title="paper title" href="/paper_files/paper/2025/hash/abc123-Abstract-Creative_AI_Track.html">8bit-GPT</a>
<span class="paper-authors">Some Artist</span></div></li>"""

CVF = """<dt class="ptitle"><br><a href="/content/CVPR2025/html/Ahmed_Towards_Source-Free_Machine_Unlearning_CVPR_2025_paper.html">Towards Source-Free Machine Unlearning</a></dt>
<dd>
<form id="f1" action="/CVPR2025" method="post" class="authsearch">
<input type="hidden" name="query_author" value="Sk Miraj Ahmed">
<a href="#">Sk Miraj Ahmed</a>,
</form>
<form id="f2" action="/CVPR2025" method="post" class="authsearch">
<input type="hidden" name="query_author" value="Umit Yigit Basaran">
<a href="#">Umit Yigit Basaran</a>
</form>
</dd>
<dd>
[<a href="/content/CVPR2025/papers/Ahmed_Towards_Source-Free_Machine_Unlearning_CVPR_2025_paper.pdf">pdf</a>]
</dd>"""

ECVA = """<dt class="ptitle"><br>
<a href=papers/eccv_2024/papers_ECCV/html/4_ECCV_2024_paper.php>
Is Retain Set All You Need in Machine Unlearning?</a>
</dt><dd>
Jacopo Bonato*, Marco Cotogni, Luigi Sabetta*</dd>
<dd>[<a href='papers/eccv_2024/papers_ECCV/papers/00004.pdf'>pdf</a>]
<div class="link2">[<a href='papers/eccv_2024/papers_ECCV/papers/00004-supp.pdf'>supplementary material</a>]</div>
</dd>
<dt class="ptitle"><br>
<a href=papers/eccv_2022/papers_ECCV/html/1_ECCV_2022_paper.php>Old paper</a>
</dt><dd>Someone</dd>"""

ACL = b"""<?xml version='1.0' encoding='UTF-8'?>
<collection id="2025.acl">
  <volume id="long" type="proceedings">
    <meta><booktitle>Proceedings</booktitle></meta>
    <frontmatter><url>2025.acl-long.0</url></frontmatter>
    <paper id="1">
      <title><fixed-case>E</fixed-case>com<fixed-case>S</fixed-case>cript<fixed-case>B</fixed-case>ench: A Benchmark</title>
      <author><first>Weiqi</first><last>Wang</last><affiliation>HKUST</affiliation></author>
      <author><first>Limeng</first><last>Cui</last></author>
      <abstract>Goal-oriented <fixed-case>LLM</fixed-case> agents need planning.</abstract>
      <url hash="abc">2025.acl-long.1</url>
    </paper>
  </volume>
  <volume id="demo" type="proceedings">
    <paper id="1"><title>Demo paper</title><url>2025.acl-demo.1</url></paper>
  </volume>
</collection>"""

RSS = """<tr><td width=500>
<a href="p001.html">Learned Perceptive Forward Dynamics Model</a><br>
<i>Pascal Roth, Jonas Frey, Marco Hutter</i><br>
</td><td valign=top>
<a href="p001.pdf" target="_blank"><img src="../icon-pdf.png" border=0></a>
</td></tr>"""
RSS_PAPER = """<b>Abstract:</b>
</p><p style="text-align: justify;">
Exploration requires that robots reason about numerous ways to cover a space.
</p>"""

JMLR = """<dl>
<dt>Efficiently Escaping Saddle Points in Bilevel Optimization</dt>
<dd><b><i>Minhui Huang, Xuxing Chen</i></b>; (1):1&minus;61, 2025.
<br>[<a href='/papers/v26/22-0136.html'>abs</a>][<a target=_blank href='/papers/volume26/22-0136/22-0136.pdf'>pdf</a>]

<dt>Bayes Meets Bernstein at the Meta Level</dt>
<dd><b><i>Charles Riou, Pierre Alquier</i></b>; (2):1&minus;60, 2025.
<br>[<a href='/papers/v26/23-025.html'>abs</a>][<a target=_blank href='/papers/volume26/23-025/23-025.pdf'>pdf</a>]
</dl>"""

ARXIV_ENTRY = """<entry xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
  <id>http://arxiv.org/abs/2611.01234v2</id>
  <published>2026-11-30T17:00:00Z</published>
  <title>Stable  Diffusion
   Policies</title>
  <summary>We prove stability. It works.</summary>
  <author><name>A. Author</name></author>
  <arxiv:primary_category term="cs.RO"/>
  <category term="eess.SY"/><category term="cs.RO"/>
</entry>"""


class Parsers(unittest.TestCase):
    def test_pmlr(self):
        [p] = list(pmlr.parse(PMLR, "ICML", 2024, "v235"))
        self.assertEqual(p["id"], "pmlr:v235/abad-rocamora24a")
        self.assertEqual(p["authors"], "Elias Abad Rocamora, Yongtao Wu, Volkan Cevher")
        self.assertTrue(p["pdf_url"].endswith(".pdf"))

    def test_nips_tracks_and_pdf(self):
        a, b = list(nips.parse(NIPS, "NeurIPS", 2024))
        self.assertEqual(a["categories"], "Conference")
        self.assertEqual(a["pdf_url"], "https://papers.nips.cc/paper_files/paper/2024/file/"
                                       "000f947dcaff8fbffcc3f53a1314f358-Paper-Conference.pdf")
        self.assertEqual(b["categories"], "Creative_AI_Track")
        self.assertTrue(b["pdf_url"].endswith("abc123-Paper-Creative_AI_Track.pdf"))

    def test_nips_adapter_reused_for_iclr(self):
        page = NIPS.replace("/2024/", "/2025/")
        [p, _] = list(nips.parse(page, "ICLR", 2025, "https://proceedings.iclr.cc", "iclr"))
        self.assertEqual(p["id"], "iclr:2025/000f947dcaff8fbffcc3f53a1314f358")
        self.assertTrue(p["url"].startswith("https://proceedings.iclr.cc/paper_files/paper/2025/hash/"))
        self.assertTrue(p["pdf_url"].startswith("https://proceedings.iclr.cc/paper_files/paper/2025/file/"))

    def test_cvf(self):
        [p] = list(cvf.parse(CVF, "CVPR", 2025))
        self.assertEqual(p["title"], "Towards Source-Free Machine Unlearning")
        self.assertEqual(p["authors"], "Sk Miraj Ahmed, Umit Yigit Basaran")
        self.assertTrue(p["pdf_url"].endswith("_CVPR_2025_paper.pdf"))

    def test_ecva_filters_year(self):
        [p] = list(ecva.parse(ECVA, "ECCV", 2024))
        self.assertEqual(p["id"], "ecva:eccv_2024/4")
        self.assertEqual(p["authors"], "Jacopo Bonato, Marco Cotogni, Luigi Sabetta")
        self.assertTrue(p["pdf_url"].endswith("/00004.pdf"))

    def test_acl_volumes_and_abstract(self):
        [p] = list(acl.parse(ACL, "ACL", 2025, "2025.acl", ["long"]))
        self.assertEqual(p["id"], "acl:2025.acl-long.1")
        self.assertEqual(p["title"], "EcomScriptBench: A Benchmark")
        self.assertEqual(p["authors"], "Weiqi Wang, Limeng Cui")
        self.assertEqual(p["abstract"], "Goal-oriented LLM agents need planning.")
        self.assertEqual(p["pdf_url"], "https://aclanthology.org/2025.acl-long.1.pdf")

    def test_rss(self):
        [p] = list(rss.parse(RSS, "RSS", 2025, "rss21"))
        self.assertEqual(p["id"], "rss:rss21/p001")
        self.assertEqual(p["authors"], "Pascal Roth, Jonas Frey, Marco Hutter")
        self.assertTrue(rss.parse_abstract(RSS_PAPER).startswith("Exploration requires"))

    def test_jmlr_unclosed_dd_is_fast(self):
        # JMLR never closes <dd>; an earlier full-entry regex hung for minutes on the real page.
        big = JMLR * 300
        t = time.time()
        ps = list(jmlr.parse(big, "JMLR", 2025, 26))
        self.assertLess(time.time() - t, 2.0)
        self.assertEqual(ps[1]["id"], "jmlr:v26/23-025")
        self.assertEqual(ps[0]["authors"], "Minhui Huang, Xuxing Chen")

    def test_arxiv_primary_first_and_version_stripped(self):
        p = arxiv_parse(ET.fromstring(ARXIV_ENTRY))
        self.assertEqual(p["id"], "arxiv:2611.01234")
        self.assertEqual(p["categories"], "cs.RO eess.SY")
        self.assertEqual(p["title"], "Stable Diffusion Policies")


class Logic(unittest.TestCase):
    def test_parse_day(self):
        from paperhub import __main__ as m
        today = dt.date(2026, 12, 1)  # a Tuesday
        self.assertEqual(m.parse_day("monday", today), dt.date(2026, 11, 30))
        self.assertEqual(m.parse_day("tuesday", today), today)
        self.assertEqual(m.parse_day("5d", today), dt.date(2026, 11, 26))
        self.assertEqual(m.parse_day("2026-11-03", today), dt.date(2026, 11, 3))

    def test_merge_write_keeps_abstract(self):
        from paperhub import store
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.jsonl"
            store.merge_write(f, [{"id": "a", "title": "T", "abstract": "kept"}])
            n = store.merge_write(f, [{"id": "a", "title": "T2", "abstract": None}, {"id": "b", "title": "B"}])
            rows = {r["id"]: r for r in store.read(f)}
            self.assertEqual(n, 2)
            self.assertEqual(rows["a"]["abstract"], "kept")
            self.assertEqual(rows["a"]["title"], "T2")

    def test_score_prefers_control(self):
        from paperhub.digest import load_interests, score
        topics, cats = load_interests()
        ctrl = {"title": "Lyapunov stability of diffusion policies", "abstract": "We prove closed-loop stability.",
                "categories": "eess.SY cs.RO"}
        cv = {"title": "Faster segmentation", "abstract": "A new backbone.", "categories": "cs.CV"}
        self.assertGreater(score(ctrl, topics, cats)[0], score(cv, topics, cats)[0])

    def test_expected_latest(self):
        from paperhub.venues import expected_latest
        today = dt.date(2026, 12, 1)
        self.assertEqual(expected_latest({"frequency": "yearly", "release": 13}, today), 2025)  # NeurIPS
        self.assertEqual(expected_latest({"frequency": "yearly", "release": 7}, today), 2026)   # ICML
        self.assertEqual(expected_latest({"frequency": "biennial", "release": 10,
                                          "editions": {"2025": {}}}, today), 2025)           # ICCV odd
        self.assertEqual(expected_latest({"frequency": "biennial", "release": 10,
                                          "editions": {"2024": {}}}, today), 2026)           # ECCV even



BIB = r"""@Proceedings{pmlr-v235,
  title = 	 {Proceedings of the 41st International Conference on Machine Learning},
  volume = 	 {235},
}

@InProceedings{pmlr-v235-abad-rocamora24a,
  title = 	 {Revisiting Character-level Adversarial Attacks for {L}anguage Models},
  author =       {Abad Rocamora, Elias and Wu, Yongtao and Cevher, Volkan},
  pages = 	 {1--30},
  pdf = 	 {https://raw.githubusercontent.com/mlresearch/v235/main/assets/abad-rocamora24a/abad-rocamora24a.pdf},
  url = 	 {https://proceedings.mlr.press/v235/abad-rocamora24a.html},
  abstract = 	 {We study $\mathcal{O}(\sqrt{T})$ regret for {nested {braces}} and A\&B tests. 100\% sure.}
}

@InProceedings{pmlr-v235-nobs24a,
  title = 	 {No abstract here},
  author =       {Doe, Jane},
  url = 	 {https://proceedings.mlr.press/v235/nobs24a.html},
}
"""


class PmlrBib(unittest.TestCase):
    def test_bib_parsing(self):
        a, b = list(pmlr.parse_bib(BIB, "ICML", 2024, "v235"))
        self.assertEqual(a["id"], "pmlr:v235/abad-rocamora24a")
        self.assertEqual(a["title"], "Revisiting Character-level Adversarial Attacks for Language Models")
        self.assertEqual(a["authors"], "Elias Abad Rocamora, Yongtao Wu, Volkan Cevher")
        self.assertEqual(a["abstract"], r"We study $\mathcal{O}(\sqrt{T})$ regret for {nested {braces}} and A&B tests. 100% sure.")
        self.assertTrue(a["pdf_url"].endswith("abad-rocamora24a.pdf"))
        self.assertIsNone(b["abstract"])          # missing abstract -> None, entry still parsed
        self.assertEqual(len([1 for _ in pmlr.parse_bib(BIB, "ICML", 2024, "v235")]), 2)  # Proceedings header skipped

    def test_validate_requires_abstracts(self):
        from paperhub.checks import validate
        ps = [{"id": str(i), "title": "t", "authors": "a", "pdf_url": "p", "url": "u"} for i in range(20)]
        self.assertTrue(any("abstract" in p for p in validate(ps, 1, abstracts=True)))
        self.assertEqual(validate(ps, 1, abstracts=False), [])


class AbstractPages(unittest.TestCase):
    def test_cvf_page(self):
        page = '<div id="abstract">\n    We study <i>unlearning</i> at scale.\n    </div><font size="5">Related'
        self.assertEqual(cvf.parse_abstract(page), "We study unlearning at scale.")

    def test_ecva_page_strips_quotes(self):
        page = '<div id="abstract">\n"In this paper, we introduce SCAR."\n<font size="5"><br /><b>Related Material</b>'
        self.assertEqual(ecva.parse_abstract(page), "In this paper, we introduce SCAR.")

    def test_nips_page(self):
        page = '<p class="paper-abstract"><p>We propose MicroAdam.</p>\n</p>\n        </section>'
        self.assertEqual(nips.parse_abstract(page), "We propose MicroAdam.")

    def test_missing_abstract_is_none(self):
        self.assertIsNone(cvf.parse_abstract("<html>nothing</html>"))
        self.assertIsNone(nips.parse_abstract("<html>nothing</html>"))


class Search(unittest.TestCase):
    ROWS = [
        ("pmlr:v1/a", "pmlr", "ICML", 2026, "Interpretable Medical Image Segmentation", "Ann Lee, Bo Chen",
         "We segment lesions. Segmentation models are opaque."),
        ("pmlr:v1/b", "pmlr", "ICML", 2026, "Efficient CoT Reasoning with Segment-Level Trimming", "Cy Dee",
         "We trim reasoning segments to shorten chains of thought."),
        ("cvf:CVPR2026/c", "cvf", "CVPR", 2026, "Zero-shot Segmentations", "Ann Lee", None),
        ("arxiv:2611.1", "arxiv", "arXiv", 2026, "Lyapunov MPC", "Eva Fox, Gus Hill", "Model predictive control with certificates."),
        ("x:1", "pmlr", "COLT", 2026, "Quasar Detection Basics", "Zed Ng", "Short text here."),
        ("x:2", "pmlr", "COLT", 2026, "Basics of Telescopes", "Zed Ng", "Short text on quasar light curves."),
    ]

    def setUp(self):
        import sqlite3
        from paperhub import search
        self.search = search
        self.src = sqlite3.connect(":memory:")
        self.src.row_factory = sqlite3.Row
        self.src.execute("CREATE TABLE papers (id, source, venue, year, title, authors, abstract, url, added_at)")
        self.src.executemany("INSERT INTO papers VALUES (?,?,?,?,?,?,?,?, '2026-12-01 00:00:00')",
                             [r + ("http://x",) for r in self.ROWS])
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "search.db"

    def tearDown(self):
        self.tmp.cleanup()

    def run_search(self, q, **kw):
        con, _ = self.search.open_index(self.src, self.path)
        return self.search.search(con, q, **kw)

    def test_exact_word_not_stemmed_but_plural_ok(self):
        total, _, rows = self.run_search("segmentation")
        ids = {r["id"] for r in rows}
        self.assertEqual(ids, {"pmlr:v1/a", "cvf:CVPR2026/c"})       # "Segmentations" via prefix; CoT "segments" excluded
        self.assertEqual(total, 2)

    def test_filters_and_counts(self):
        total, counts, rows = self.run_search("segmentation", venue="icml")
        self.assertEqual([r["id"] for r in rows], ["pmlr:v1/a"])
        self.assertEqual([(c["venue"], c["year"], c["n"]) for c in counts], [("ICML", 2026, 1)])

    def test_title_match_outranks_abstract_match(self):
        _, _, rows = self.run_search("quasar")
        self.assertEqual([r["id"] for r in rows], ["x:1", "x:2"])

    def test_author_filter(self):
        _, _, rows = self.run_search("", author="Ann Lee")
        self.assertEqual({r["id"] for r in rows}, {"pmlr:v1/a", "cvf:CVPR2026/c"})
        _, _, rows = self.run_search("segmentation", author="Cy Dee")
        self.assertEqual(rows, [])

    def test_hostile_input_cannot_break_query(self):
        for q in ('model" OR (', "a*b NEAR/2 c", "title: x", "---", "'; DROP TABLE papers; --"):
            self.run_search(q)   # must not raise
        self.assertEqual(self.run_search("")[0], 0)

    def test_index_rebuilds_when_papers_change(self):
        con, rebuilt = self.search.open_index(self.src, self.path)
        self.assertTrue(rebuilt)
        con.close()
        _, rebuilt = self.search.open_index(self.src, self.path)
        self.assertFalse(rebuilt)
        self.src.execute("UPDATE papers SET abstract='now about pulsar' WHERE id='cvf:CVPR2026/c'")
        self.assertEqual(self.run_search("pulsar")[0], 1)    # abstract filled later -> index refreshed

    def test_parallel_rebuilds_do_not_collide(self):
        # several deep-read agents may rebuild the index at once; each must use its own temp file
        import os
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(4) as ex:
            list(ex.map(_build_index_in_child, [str(self.path)] * 8))
        self.assertTrue(self.path.exists())
        self.assertEqual(self.run_search("quasar")[0], 2)
        self.assertEqual([f for f in os.listdir(self.tmp.name) if f.endswith(".tmp")], [])


class Reading(unittest.TestCase):
    def test_paths_distinct_for_dotted_arxiv_ids(self):
        from paperhub import reading
        a = {"id": "arxiv:2611.37732", "source": "arxiv", "venue": "arXiv", "year": 2026}
        b = {"id": "arxiv:2611.41546", "source": "arxiv", "venue": "arXiv", "year": 2026}
        self.assertNotEqual(reading.text_path(a), reading.text_path(b))
        self.assertTrue(str(reading.text_path(a)).endswith("2611.37732.txt"))
        self.assertTrue(str(reading.deep_path(b)).endswith("2611.41546.md"))


class Trend(unittest.TestCase):
    def test_usable_editions_and_area_counts(self):
        import sqlite3
        from paperhub import search, trend
        src = sqlite3.connect(":memory:")
        src.row_factory = sqlite3.Row
        src.execute("CREATE TABLE papers (id, source, venue, year, title, authors, abstract, url, added_at)")
        rows = []
        for i in range(120):                       # complete edition: every abstract present, 12 match "agentic"
            rows.append((f"a{i}", "pmlr", "ICLR", 2026, f"T{i}", "x", "agentic loop" if i < 12 else "other text", "u", "2026-01-01"))
        for i in range(120):                       # incomplete edition: only half have abstracts -> must be excluded
            rows.append((f"b{i}", "pmlr", "ICML", 2026, f"T{i}", "x", "agentic" if i < 60 else None, "u", "2026-01-01"))
        for i in range(5):                         # tiny edition -> excluded
            rows.append((f"c{i}", "pmlr", "COLT", 2026, f"T{i}", "x", "agentic", "u", "2026-01-01"))
        src.executemany("INSERT INTO papers VALUES (?,?,?,?,?,?,?,?,?)", rows)
        ok, skipped = trend.usable_editions(src)
        self.assertEqual(ok, {("ICLR", 2026): 120})
        self.assertEqual(set(skipped), {("ICML", 2026), ("COLT", 2026)})
        with tempfile.TemporaryDirectory() as d:
            idx, _ = search.open_index(src, Path(d) / "s.db")
            self.assertEqual(trend.area_counts(idx, ['"agentic"', '"tool use"'])[("ICLR", 2026)], 12)

# Trimmed real /works response (ICRA 2026, 2026-12-08): one paper with an arXiv copy, one without, one erratum.
OPENALEX = """{"meta": {"count": 3, "cost_usd": 0.0001}, "results": [
 {"id": "https://openalex.org/W4417080391", "doi": "https://doi.org/10.1109/icra57385.2026.11696546",
  "title": "MolmoAct: Action Reasoning Models that can Reason in Space", "type": "article",
  "authorships": [{"author": {"display_name": "Jason Lee"}}, {"author": {"display_name": "Jiafei Duan"}}],
  "abstract_inverted_index": {"Reasoning": [0, 4], "is": [1], "essential": [2], "for": [3]},
  "publication_date": "2026-06-01", "publication_year": 2026,
  "ids": {"openalex": "https://openalex.org/W4417080391", "doi": "https://doi.org/10.1109/icra57385.2026.11696546",
          "arxiv": "https://arxiv.org/abs/2508.07917"},
  "primary_location": {"pdf_url": null, "source": {"display_name": "Proceedings - IEEE International Conference on Robotics and Automation/Proceedings"}}},
 {"id": "https://openalex.org/W1", "doi": "https://doi.org/10.1109/x.1", "title": "A  Paywalled\\nPaper", "type": "article",
  "authorships": [], "abstract_inverted_index": null, "publication_date": "2026-06-01", "publication_year": 2026,
  "ids": {"openalex": "https://openalex.org/W1"}, "primary_location": {"pdf_url": null, "source": null}},
 {"id": "https://openalex.org/W2", "title": "Correction to: something", "type": "erratum",
  "ids": {}, "primary_location": {}}]}"""


class OpenAlex(unittest.TestCase):
    def test_parse_rebuilds_abstract_links_arxiv_and_skips_errata(self):
        from paperhub.sources import openalex
        ps = list(openalex.parse(OPENALEX, "ICRA", 2026))
        self.assertEqual([p["id"] for p in ps], ["openalex:W4417080391", "openalex:W1"])
        a, b = ps
        self.assertEqual(a["abstract"], "Reasoning is essential for Reasoning")
        self.assertEqual(a["pdf_url"], "https://arxiv.org/pdf/2508.07917")
        self.assertEqual(a["authors"], "Jason Lee, Jiafei Duan")
        self.assertEqual((a["venue"], a["year"], a["source"]), ("ICRA", 2026, "openalex"))
        self.assertEqual(a["url"], "https://doi.org/10.1109/icra57385.2026.11696546")
        self.assertEqual(b["title"], "A Paywalled Paper")
        self.assertIsNone(b["pdf_url"])
        self.assertIsNone(b["abstract"])

    def test_arxiv_id_strips_version(self):
        from paperhub.sources.openalex import arxiv_id
        self.assertEqual(arxiv_id({"ids": {"arxiv": "https://arxiv.org/abs/2507.05240v3"}}), "2507.05240")
        self.assertIsNone(arxiv_id({"ids": {}}))

    def test_validate_allows_missing_pdfs_for_openalex(self):
        from paperhub.checks import validate
        from paperhub.sources import openalex
        ps = list(openalex.parse(OPENALEX, "ICRA", 2026))
        self.assertTrue(any("pdf_url" in p for p in validate(ps, 1, False)))          # default needs 90% PDFs
        self.assertFalse(any("pdf_url" in p for p in validate(ps, 1, False, openalex.MIN_PDF)))


class Cites(unittest.TestCase):
    W = {"id": "https://openalex.org/W9", "title": "A citing paper", "type": "article", "authorships": [],
         "publication_date": "2026-12-05", "publication_year": 2026, "ids": {"arxiv": "https://arxiv.org/abs/2612.00001"},
         "primary_location": {}, "cited_by_count": 0,
         "referenced_works": ["https://openalex.org/W1", "https://openalex.org/W77"]}

    def test_merge_marks_anchors_and_keeps_first_seen(self):
        from paperhub.cites import merge
        recs = {}
        new = merge(recs, [self.W], {"W1": "Base", "W2": "MSACL"}, "2026-12-08")
        self.assertEqual(new, ["openalex:W9"])
        r = recs["openalex:W9"]
        self.assertEqual((r["cites"], r["first_seen"], r["arxiv"]), (["Base"], "2026-12-08", "arxiv:2612.00001"))
        w2 = dict(self.W, referenced_works=["https://openalex.org/W2"])
        self.assertEqual(merge(recs, [w2], {"W1": "Base", "W2": "MSACL"}, "2026-12-09"), [])   # not new again
        self.assertEqual(recs["openalex:W9"]["cites"], ["Base", "MSACL"])                    # anchors unioned
        self.assertEqual(recs["openalex:W9"]["first_seen"], "2026-12-08")

    def test_first_run_dates_backlog_by_publication(self):
        from paperhub.cites import merge
        recs = {}
        merge(recs, [self.W], {"W1": "Base"}, "2026-12-08", initial=True)
        self.assertEqual(recs["openalex:W9"]["first_seen"], "2026-12-05")


def _build_index_in_child(path):
    """Module-level so ProcessPoolExecutor can pickle it: build the index from Search.ROWS in a new process."""
    import sqlite3
    from paperhub import search
    src = sqlite3.connect(":memory:")
    src.row_factory = sqlite3.Row
    src.execute("CREATE TABLE papers (id, source, venue, year, title, authors, abstract, url, added_at)")
    src.executemany("INSERT INTO papers VALUES (?,?,?,?,?,?,?,?, '2026-12-01 00:00:00')",
                    [r + ("http://x",) for r in Search.ROWS])
    search.build(src, Path(path))


class ArxivPlan(unittest.TestCase):
    def test_empty_recent_days_do_not_advance_catch_up(self):
        # the API lags: days fetched with 0 papers must be retried, so the window starts from the last day with papers
        import sqlite3
        from paperhub import db
        from paperhub.__main__ import arxiv_plan, OVERLAP_DAYS
        con = sqlite3.connect(":memory:")
        con.executescript(db.SCHEMA)
        con.executemany("INSERT INTO fetch_log (source, day, seen, new) VALUES ('arxiv', ?, ?, ?)",
                        [("2026-12-04", 539, 408), ("2026-12-05", 0, 0), ("2026-12-06", 0, 0),
                         ("2026-12-07", 0, 0), ("2026-12-08", 0, 0)])
        a = SimpleNamespace(day=None, frm=None, to=None)
        d0, d1, _ = arxiv_plan(con, a, dt.date(2026, 12, 15))
        self.assertEqual(d0, dt.date(2026, 12, 4) - dt.timedelta(days=OVERLAP_DAYS))
        self.assertEqual(d1, dt.date(2026, 12, 15))


if __name__ == "__main__":
    unittest.main()
