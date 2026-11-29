"""Cut each AI page down to the passages a coder has to read.

A passage is the text block that mentions AI plus the block before and after it (figures often sit
in the next sentence or a side box). Overlapping windows on one page are merged.

Output: data/snippets/<slug>.jsonl with {page, text}; prints characters per company.
Usage: .venv/bin/python analysis/snippets.py
"""
import csv, json, pathlib, re, sys

import fitz

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from extract import CACHE, ROOT, mentions_ai, slug  # noqa: E402

OUT = ROOT / "data" / "snippets"


def passages(page: fitz.Page) -> list[str]:
    blocks = [re.sub(r"\s+", " ", b[4]).strip() for b in page.get_text("blocks") if b[6] == 0]
    blocks = [b for b in blocks if b]
    keep = set()
    for i, b in enumerate(blocks):
        if mentions_ai(b):
            keep.update({i - 1, i, i + 1})
    keep = sorted(k for k in keep if 0 <= k < len(blocks))
    out, run = [], []
    for k in keep:
        if run and k != run[-1] + 1:
            out.append(" ".join(blocks[j] for j in run))
            run = []
        run.append(k)
    if run:
        out.append(" ".join(blocks[j] for j in run))
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    with (ROOT / "data" / "reports.csv").open() as f:
        companies = [slug(r["company"]) for r in csv.DictReader(f)]
    for s in companies:
        pages_file = ROOT / "data" / "pages" / f"{s}.jsonl"
        pdf = CACHE / f"{s}.pdf"
        if not pages_file.exists() or not pdf.exists():
            continue
        pages = [json.loads(line)["page"] for line in pages_file.open()]
        doc = fitz.open(str(pdf))
        n = 0
        with (OUT / f"{s}.jsonl").open("w") as f:
            for p in pages:
                for text in passages(doc[p - 1]):
                    n += len(text)
                    f.write(json.dumps({"page": p, "text": text}, ensure_ascii=False) + "\n")
        total += n
        print(f"{s}\t{len(pages)} pages\t{n} chars")
    print("total chars", total)


if __name__ == "__main__":
    main()
