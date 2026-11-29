"""Checks that the page prose matches the data and that the figure check works.

Run: .venv/bin/python -m pytest -q   (or .venv/bin/python tests/test_data.py)
"""
import csv, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
from validate import checkable, numbers  # noqa: E402

CLAIMS = list(csv.DictReader((ROOT / "data" / "claims.csv").open()))
COMPANIES = list(csv.DictReader((ROOT / "data" / "companies.csv").open()))
PAGE = re.sub(r"\s+", " ", (ROOT / "public" / "index.html").read_text())


def companies(pred):
    return {c["company"] for c in CLAIMS if pred(c)}


def test_numbers_strip_separators():
    assert numbers("EUR 1,2 Mio.") == ["12"]
    assert numbers("roughly 70%") == ["70"]
    assert numbers("EUR 405.7 million") == ["4057"]
    assert numbers("about half") == []


def test_checkable_rule():
    base = dict(evidence="measured", figure="10%", period="2025", baseline="yes", scope="group", ai_bundled=False)
    assert checkable(base)
    assert not checkable(dict(base, ai_bundled=True))
    assert not checkable(dict(base, scope="pilot"))
    assert not checkable(dict(base, period=""))


def test_headline_numbers_match_page():
    assert len(COMPANIES) == 60
    assert sum(int(c["ai_pages"]) > 0 for c in COMPANIES) == 59
    assert len(companies(lambda c: c["evidence"] == "measured")) == 8
    checkable = [c for c in CLAIMS if c["checkable"] == "True"]
    assert [(c["company"], c["path"]) for c in checkable] == [("SAP SE", "innovate")]  # selling AI, not using it
    assert "None</strong> shows a gain from its own use of AI" in PAGE
    assert "all 60 DAX and ATX companies" in PAGE and "59 write about AI. 8 report a measured result." in PAGE


def test_section_numbers_match_page():
    measured = [c for c in CLAIMS if c["evidence"] == "measured"]
    assert len(measured) == 15 and "Fifteen claims from eight companies" in PAGE
    assert len(CLAIMS) == 66 and "All 66 claims" in PAGE
    assert sum(c["evidence"] == "qualitative" for c in CLAIMS) == 49
    assert sum(c["evidence"] == "target" for c in CLAIMS) == 2
    assert "49 of 66 claims have no number at all, and 2 are targets" in PAGE
    pages = sum(int(c["ai_pages"]) for c in COMPANIES)
    total = sum(int(c["report_pages"]) for c in COMPANIES)
    assert pages == 1019 and 21500 < total < 22500 and "1,019 of about 22,000" in PAGE
    telekom = next(c for c in COMPANIES if c["company"] == "Deutsche Telekom AG")
    assert telekom["ai_pages"] == "62" and telekom["claims"] and "62 pages that mention AI" in PAGE
    assert not companies(lambda c: c["company"] == "Deutsche Telekom AG" and c["evidence"] != "qualitative")


def test_failure_counts_match_page():
    m = [c for c in CLAIMS if c["evidence"] == "measured"]
    assert sum(c["scope"] not in ("group", "unit") for c in m) == 8
    assert sum(c["baseline"] != "yes" for c in m) == 8
    assert "8 of the 15 measured claims have none" in PAGE and "8 of the 15 measured claims fail here" in PAGE
    assert all(not c["figure"] for c in CLAIMS if c["evidence"] == "qualitative")


def test_every_claim_has_valid_page_link():
    for c in CLAIMS:
        assert c["pdf_url"].startswith("https://"), c["company"]
        assert int(c["page"]) > 0
        assert len(c["claim"].split()) <= 35, c["claim"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
