"""ACL Anthology (ACL, EMNLP, NAACL, EACL, Findings). Uses the anthology's source XML on GitHub,
which includes abstracts. params: collection = "2025.acl", volumes = ["long", "short"]."""
import xml.etree.ElementTree as ET

from ..http import get

CHECK = dict(series="NAACL", year=2025, params={"collection": "2025.naacl", "volumes": ["long"]},
             min_papers=500)
HAS_ABSTRACTS = True
RAW = "https://raw.githubusercontent.com/acl-org/acl-anthology/master/data/xml/{}.xml"


def _text(el):
    return " ".join("".join(el.itertext()).split()) if el is not None else None


def parse(xml_text, series, year, collection, volumes):
    root = ET.fromstring(xml_text)
    for vol in root.findall("volume"):
        vid = vol.get("id")
        if volumes and vid not in volumes:
            continue
        for p in vol.findall("paper"):
            aid = _text(p.find("url")) or f"{collection}-{vid}.{p.get('id')}"
            if not aid or aid.startswith("http"):
                aid = f"{collection}-{vid}.{p.get('id')}"
            authors = [" ".join(filter(None, [_text(a.find("first")), _text(a.find("last"))]))
                       for a in p.findall("author")]
            yield {
                "id": f"acl:{aid}", "source": "acl", "venue": series, "year": year,
                "title": _text(p.find("title")), "authors": ", ".join(authors) or None,
                "abstract": _text(p.find("abstract")), "categories": vid,
                "url": f"https://aclanthology.org/{aid}/", "pdf_url": f"https://aclanthology.org/{aid}.pdf",
            }


def fetch(series, year, params, known=frozenset()):
    c = params["collection"]
    yield from parse(get(RAW.format(c), delay=1).content, series, year, c, params.get("volumes"))
