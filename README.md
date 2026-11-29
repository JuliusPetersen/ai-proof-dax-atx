# What DAX and ATX companies can prove about AI

Every AI value claim in the 2025 annual reports of the 60 DAX and ATX companies, with the page it
comes from, sorted into measured results, targets and statements without a number.

Live: https://ai-proof-dax-atx.bot-pulse.workers.dev

## What it found
- 59 of 60 reports write about AI, on 1,019 of about 22,000 pages.
- 34 companies claim some AI outcome for themselves. 10 put a number on it, 8 report a measured result.
- No company shows a gain from its own use of AI that passes five basic tests (measured, figure and period,
  baseline, group or unit scope, AI not bundled with other drivers). The one claim that passes is SAP's share
  of cloud order entry that included Business AI in Q4 2025, a sales figure for selling AI.
- 15 of the 17 claims with a number are about saving cost or effort. BCG Henderson Institute's US study
  (July 2026) found that most AI leaders use AI to scale instead. Different methods, so this is a contrast,
  not a test.
- The precise AI numbers in these reports describe AI as a market (Infineon, AT&S, HOCHTIEF, RWE), not
  AI used inside the company.

## Who it is for
Anyone preparing an AI business case for a German or Austrian board who needs to show what peers have
actually put on the record, and the bar a claim should clear before a CFO believes it.

## How it works
1. `data/reports.csv` lists the report PDFs (from each company's investor relations page).
2. `analysis/extract.py` downloads them to `.cache/` and keeps the pages that mention AI.
3. `analysis/snippets.py` cuts those pages to the passages around each mention.
4. Coding follows `analysis/CODEBOOK.md`. Claude subagents coded the passages using
   `analysis/CODER_BRIEF.md`; results are in `data/coded/`.
5. `analysis/validate.py` checks every claim against the codebook and that every number in a figure
   appears on the cited page, then writes `data/claims.csv`, `data/companies.csv` and the page data.
6. I read every measured and target claim against its page and corrected twelve codings. The reasons
   are in the `doubts` and `notes` fields of each coded file and in section 6 of the codebook. The biggest
   correction was to my own rule: the first version would have counted SAP's 31% operating profit growth
   as a checkable AI result, although the CEO letter credits efficiency in general.
7. `analysis/numbers_near_ai.py` is a safety net that lists every sentence on an AI page that names AI
   and carries a number, so a coder cannot silently miss one.

The report text itself is not in this repository. Run the scripts to rebuild it locally.

```
python3 -m venv .venv && .venv/bin/pip install pypdf cryptography pymupdf
.venv/bin/python analysis/extract.py
.venv/bin/python analysis/snippets.py
.venv/bin/python analysis/validate.py
.venv/bin/python tests/test_data.py
```

SAP and Bayer block scripted downloads, so I read those two reports in a browser with pdf.js and stored
only the pages behind the coded claims.

## Decisions
- **Annual reports only.** They are the one channel that is audited or at least reviewed and published
  by every company in the same season. Investor days carry more numbers (Deutsche Telekom, 5 Oct 2026)
  but are not comparable across companies.
- **Own words, no quotes.** Claims are paraphrased with the page number, so the register can be shared
  without republishing report text.
- **Strict on the cause.** "Digitalisation and automation" without AI does not count. "AI and
  automation" counts but is marked as bundled.
- **AI as demand is not AI use.** Revenue from selling into AI data centres is noted per company, not
  counted as a claim.

## Not validated yet
- No consultant, finance team or investor relations team has used it. Next step: show it to three to five
  of them and ask which claims they would cite and what is missing.
- No second human coder, so agreement between coders is not measured.
- The save, scale and innovate labels follow BCG Henderson Institute's three paths; mapping report text
  to them is my reading.

## What exists already
Evident AI tracks disclosed AI outcomes for 50 banks (private benchmark). The St. Louis Fed and Barclays
studied US earnings calls in 2026. BCG Henderson Institute scored 600+ US companies from the outside.
FTI Consulting and Trinity College Dublin rated AI governance disclosure in the STOXX Europe 50 (2024).
WIK analysed AI topics in DAX reports 2022 to 2024. I found no claim-level, page-cited register for
German or Austrian companies. The search log is in the application notes.

## Author
Julius Petersen, MSc student at Nova SBE in Lisbon. Built with Claude Code.
[LinkedIn](https://www.linkedin.com/in/julius-petersen-is)

Independent work from public annual reports. Not affiliated with or endorsed by any company named here.
