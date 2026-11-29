"""Download the annual reports listed in data/reports.csv and pull out the pages that talk about AI.

Output: data/pages/<slug>.jsonl, one line per page that mentions AI, with the page number as printed
in the PDF viewer (1-based) and the page text. PDFs stay in .cache/ and are never committed.

Usage: .venv/bin/python analysis/extract.py [slug ...]
"""
import csv, json, pathlib, re, subprocess, sys

import fitz  # PyMuPDF: faster than pypdf and opens the AES-encrypted reports

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "pdf"
PAGES = ROOT / "data" / "pages"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"

# Word-boundary patterns. "KI" and "AI" are case-sensitive to avoid "Kiel", "maintain", "AIRBUS" etc.
AI_TERMS = re.compile(
    r"\b(KI|AI|GenAI|Gen-AI|KI-\w+|AI-\w+)\b"
    r"|künstliche[nrsm]? Intelligenz|artificial intelligence|generative[n]? (KI|AI)"
    r"|machine learning|maschinelle[sn]? Lernen|large language model|LLM|agentic|KI-Agent|AI agent"
    r"|Copilot|ChatGPT"
)
AI_TERMS_CI = re.compile(r"künstliche[nrsm]? intelligenz|artificial intelligence|machine learning|maschinelle[sn]? lernen"
                         r"|large language model|generative ai|generative ki|agentic|copilot|chatgpt", re.I)


def slug(company: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", company.lower()).strip("-")


def mentions_ai(text: str) -> bool:
    return bool(AI_TERMS.search(text) or AI_TERMS_CI.search(text))


def download(url: str, dest: pathlib.Path) -> bool:
    if dest.exists() and dest.stat().st_size > 100_000:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["curl", "-sSL", "--fail", "--max-time", "300", "-A", UA, "-o", str(dest), url],
                       capture_output=True, text=True)
    if r.returncode != 0 or not dest.exists() or dest.read_bytes()[:4] != b"%PDF":
        print("  download failed:", url, r.stderr.strip()[:200])
        dest.unlink(missing_ok=True)
        return False
    return True


def extract(pdf: pathlib.Path, out: pathlib.Path) -> tuple[int, int]:
    doc = fitz.open(str(pdf))
    n_ai = 0
    with out.open("w") as f:
        for i, page in enumerate(doc, start=1):
            text = re.sub(r"[ \t]+", " ", page.get_text())
            if mentions_ai(text):
                n_ai += 1
                f.write(json.dumps({"page": i, "text": text}, ensure_ascii=False) + "\n")
    return doc.page_count, n_ai


def main(only: list[str]) -> None:
    PAGES.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader((ROOT / "data" / "reports.csv").open()))
    summary = []
    for row in rows:
        s = slug(row["company"])
        if only and s not in only:
            continue
        url = row["pdf_url"].strip()
        if not url.lower().startswith("http"):
            summary.append((s, "no pdf", 0, 0))
            continue
        pdf = CACHE / f"{s}.pdf"
        print(s)
        if not download(url, pdf):
            summary.append((s, "download failed", 0, 0))
            continue
        try:
            total, n_ai = extract(pdf, PAGES / f"{s}.jsonl")
        except Exception as e:
            print("  extract failed:", e)
            summary.append((s, "extract failed", 0, 0))
            continue
        summary.append((s, "ok", total, n_ai))
    with (ROOT / "data" / "extract_summary.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["slug", "status", "pages", "ai_pages"])
        w.writerows(summary)
    for row in summary:
        print(*row, sep="\t")


if __name__ == "__main__":
    main(sys.argv[1:])
