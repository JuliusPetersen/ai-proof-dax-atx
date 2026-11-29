"""Second-pass safety net: list every sentence on an AI page that names AI and carries a number.

A coder can miss a figure that sits outside the passage window. This scan reads full pages.
Usage: .venv/bin/python analysis/numbers_near_ai.py [slug ...]
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
AI = re.compile(r"\b(KI|AI|GenAI|LLM)\b|künstliche|artificial intelligence|generative|machine learning|maschinell", re.I)
NUM = re.compile(r"\d+([.,]\d+)?\s?(%|Prozent|percent|per cent|million|billion|Mio|Mrd|bn|hours|Stunden|FTE|days|Tage|minutes|Minuten|x\b)", re.I)
MACRO = re.compile(r"economic growth|GDP|Wirtschaftswachstum|BIP|interest rate|inflation", re.I)
for f in sorted((ROOT / "data" / "pages").glob("*.jsonl")):
    if sys.argv[1:] and f.stem not in sys.argv[1:]:
        continue
    for line in f.open():
        d = json.loads(line)
        text = re.sub(r"\s+", " ", d["text"])
        for sent in re.split(r"(?<=[.;!?])\s+", text):
            if AI.search(sent) and NUM.search(sent) and not MACRO.search(sent) and len(sent) < 600:
                print(f.stem, d["page"], "|", sent[:300])
