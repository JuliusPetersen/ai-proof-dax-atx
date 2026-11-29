# Brief for coding agents

You code AI value claims in annual reports. Work only with files in /Users/juliuspetersen/Claude/ai-value-ledger.

1. Read `analysis/CODEBOOK.md` fully. Follow it strictly.
2. For each company slug you are given:
   - Read `data/snippets/<slug>.jsonl` (passages around every AI mention, with page numbers).
   - When a passage is cut off or you need the surrounding text, look up that page in
     `data/pages/<slug>.jsonl` (full page text). Use grep or a short python snippet, not a full read.
   - Write `data/coded/<slug>.json` right away, before moving to the next company:
     ```json
     {"sector": "<one of: automotive, industrials, chemicals_materials, healthcare_pharma, insurance, banks_financial_services, tech_telecom, consumer_retail, energy_utilities, real_estate_construction, transport_logistics>",
      "company_sheet": {"usage_stats": true, "ai_strategy_section": false, "ai_risk_mentioned": true, "notes": "..."},
      "claims": [{"page": 12, "also_pages": [4], "claim": "...", "figure": "...", "evidence": "measured",
                  "metric_type": "operational", "scope": "unit", "period": "2025", "baseline": "no",
                  "path": "save", "function": "customer_service", "ai_bundled": false}],
      "doubts": [{"page": 30, "why": "..."}]}
     ```
   - `figure` must be copied exactly as printed (number and unit), because a script checks that its
     digits appear on the cited page. Leave it "" for qualitative claims.
   - `claim` is your own words in English, max 30 words, no verbatim quotes.
3. After all your companies are written, run `.venv/bin/python analysis/validate.py` and fix every
   PROBLEM line that concerns your companies (wrong page, figure not on page, bad enum). Re-run until
   your companies have no problems.
4. Reply with a table: slug, number of claims by evidence level (measured / target / qualitative),
   the single most specific measured claim, and any doubts worth a human look. Keep it short.

Be strict. A report that only says AI "has potential" or lists pilots has zero claims; that is a valid
and important result. Do not inflate. Customer-facing marketing claims about what the company's AI
product does for customers are not claims unless the company reports its own revenue, orders or usage
from it.
