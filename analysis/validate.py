"""Check every coded claim against the codebook and the report text, then build the dataset.

Checks per claim: allowed values, page is an AI page of that report, and every number in `figure`
appears on the cited page (digits compared after removing separators, so "1.2 million" matches "1,2 Mio.").
Claims that fail are listed and left out of the dataset until fixed.

Output: data/claims.csv, data/companies.csv, public/data.json, public/data.js, public/*.csv
Usage: .venv/bin/python analysis/validate.py
"""
import csv, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from extract import ROOT, slug  # noqa: E402

CODED = ROOT / "data" / "coded"
ENUMS = {
    "evidence": {"measured", "target", "qualitative"},
    "metric_type": {"financial", "operational", "none"},
    "scope": {"group", "unit", "use_case", "pilot"},
    "baseline": {"yes", "no"},
    "path": {"save", "scale", "innovate"},
    "function": {"customer_service", "sales_marketing", "operations_manufacturing", "supply_chain",
                 "rnd_engineering", "it_software", "finance_hr_admin", "risk_compliance",
                 "product_offering", "cross_functional"},
}
FIELDS = ["company", "index", "sector", "page", "also_pages", "claim", "figure", "evidence", "metric_type",
          "scope", "period", "baseline", "path", "function", "ai_bundled", "checkable", "pdf_url"]


def numbers(s: str) -> list[str]:
    """Digit strings in a figure, separators removed: '1,2 Mio.' -> ['12'], 'EUR 300 million' -> ['300']."""
    return [re.sub(r"[.,\s  ']", "", m) for m in re.findall(r"\d[\d.,\s  ']*\d|\d", s)]


def page_digits(text: str) -> str:
    return re.sub(r"[.,\s  ']", "", text)


def checkable(c: dict) -> bool:
    return (c["evidence"] == "measured" and bool(c.get("figure")) and bool(c.get("period"))
            and c["baseline"] == "yes" and c["scope"] in {"group", "unit"} and not c.get("ai_bundled"))


def main() -> None:
    reports = {slug(r["company"]): r for r in csv.DictReader((ROOT / "data" / "reports.csv").open())}
    summary = {r["slug"]: r for r in csv.DictReader((ROOT / "data" / "extract_summary.csv").open())}
    claims, companies, problems = [], [], []
    for path in sorted(CODED.glob("*.json")):
        s = path.stem
        rep = reports.get(s)
        if not rep:
            problems.append((s, "-", "no row in reports.csv"))
            continue
        data = json.loads(path.read_text())
        pages = {json.loads(l)["page"]: json.loads(l)["text"] for l in (ROOT / "data" / "pages" / f"{s}.jsonl").open()}
        sheet = data["company_sheet"]
        sheet.update(company=rep["company"], index=rep["index"], sector=data.get("sector", ""),
                     ai_pages=len(pages), report_pages=data.get("report_pages") or summary.get(s, {}).get("pages", ""), pdf_url=rep["pdf_url"])
        ok_claims = 0
        for c in data["claims"]:
            bad = [f"{k}={c.get(k)!r}" for k, allowed in ENUMS.items() if c.get(k) not in allowed]
            if c.get("page") not in pages:
                bad.append(f"page {c.get('page')} is not an AI page")
            else:
                text = page_digits(pages[c["page"]])
                for n in numbers(c.get("figure") or ""):
                    if n not in text:
                        bad.append(f"figure number {n} not on page {c['page']}")
            if c["evidence"] in {"measured", "target"} and not c.get("figure"):
                bad.append("measured/target claim without figure")
            if bad:
                problems.append((s, c.get("page"), "; ".join(bad) + " | " + c.get("claim", "")[:80]))
                continue
            c = {**c, "company": rep["company"], "index": rep["index"], "sector": data.get("sector", ""),
                 "pdf_url": rep["pdf_url"], "checkable": checkable(c),
                 "also_pages": ",".join(str(p) for p in c.get("also_pages", []))}
            claims.append({k: c.get(k, "") for k in FIELDS})
            ok_claims += 1
        sheet["claims"] = ok_claims
        companies.append(sheet)

    with (ROOT / "data" / "claims.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(claims)
    comp_fields = ["company", "index", "sector", "report_pages", "ai_pages", "claims", "usage_stats",
                   "ai_strategy_section", "ai_risk_mentioned", "notes", "pdf_url"]
    with (ROOT / "data" / "companies.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=comp_fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(companies)
    (ROOT / "public").mkdir(exist_ok=True)
    payload = json.dumps({"claims": claims, "companies": companies}, ensure_ascii=False, indent=0)
    (ROOT / "public" / "data.json").write_text(payload)
    (ROOT / "public" / "data.js").write_text("window.DATA = " + payload + ";\n")  # works from file:// too
    for name in ("claims.csv", "companies.csv"):
        (ROOT / "public" / name).write_text((ROOT / "data" / name).read_text())
    print(f"{len(companies)} reports, {len(claims)} claims ok, {len(problems)} problems")
    for p in problems:
        print("PROBLEM", *p, sep="\t")


if __name__ == "__main__":
    main()
