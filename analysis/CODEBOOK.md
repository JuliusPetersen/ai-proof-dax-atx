# Codebook: what counts as an AI value claim

One annual report is read page by page (only pages that mention AI). Every statement that ties AI to a
business outcome **for the reporting company itself** becomes one row. The coder writes the claim in
their own words; no verbatim quotes go into the data.

## 1. Is it a claim?
Include a statement when all three hold:
1. **AI is the cause.** The text names AI, machine learning, generative AI, an AI agent or a named AI tool
   as what produced the outcome. "Digitalisation and automation" alone does not count. If the text
   says "AI and automation" together, include it and set `ai_bundled = true`.
2. **An outcome for the company.** Cost, time, hours, headcount effect, revenue, sales, margin, quality,
   error rate, speed, customer metric, energy or material use, risk loss, or a new product's revenue.
3. **The company itself.** Its own operations or its own AI products. Market studies, customer
   promises in a product brochure ("our AI helps customers save 30%") count only when the company
   reports its own revenue, orders or usage from that product (then it is an `innovate` claim).

Exclude: AI risk statements, governance (policies, boards, training counts), number of use cases or
pilots with no outcome, AI spending, headcount of AI experts, generic "we see great potential".
Count these separately in the company sheet (see section 4).

## 2. Fields per claim
| Field | Values | Rule |
|---|---|---|
| `page` | integer | PDF page number (as in the extracted file) |
| `claim` | text, max 30 words | own words, in English |
| `figure` | text or empty | the number as printed, e.g. "EUR 300 million", "30%", "1.2 million hours" |
| `evidence` | `measured`, `target`, `qualitative` | see below |
| `metric_type` | `financial`, `operational`, `none` | financial = money (EUR, revenue, cost, EBIT). operational = time, hours, %, cases, error rate, FTE |
| `scope` | `group`, `unit`, `use_case`, `pilot` | how wide the result is: whole group, a business unit or country, one named use case, a pilot or test |
| `period` | text or empty | year or period the figure refers to, if stated |
| `baseline` | `yes`, `no` | does the text say compared with what (prior year, before AI, control group)? |
| `path` | `save`, `scale`, `innovate` | BCG Henderson Institute's three paths (Jul 2026): save = same output with less cost or effort; scale = more output, throughput, sales or customers per unit of work; innovate = new products, services or business models |
| `function` | `customer_service`, `sales_marketing`, `operations_manufacturing`, `supply_chain`, `rnd_engineering`, `it_software`, `finance_hr_admin`, `risk_compliance`, `product_offering`, `cross_functional` | where the effect happens |
| `ai_bundled` | true or false | the figure is for "AI and automation" or "digitalisation including AI" together |

### Evidence levels
- **measured**: a result that has already happened, with a number ("in 2025 the AI assistant handled
  4 million customer queries, 25% of all contacts").
- **target**: a number for the future ("we expect EUR 1 billion savings by 2028 from AI").
- **qualitative**: an outcome that has already happened is claimed for the company, without a number ("AI shortened our design
  cycles"). Plans and expectations without a number are not claims.
  

A usage count alone ("10,000 employees use our copilot") is not an outcome. Record it only in the
company sheet. A usage share of a business process ("AI handles 30% of all incoming invoices") is an
operational outcome: `measured`, `operational`.

### Path for quality, safety and risk outcomes
Fewer errors, earlier fault detection or better quality for the same effort count as `save`. This makes `save` the
default for many statements without a number, so headline comparisons of paths use only claims with a figure.

## 3. Checkable claim (derived, not coded)
A claim is **checkable** when it is `measured`, has a `figure`, a `period`, a `baseline`, and a scope of
`group` or `unit`, and the figure is not bundled with other drivers (`ai_bundled = false`). That is the bar a CFO or auditor would ask for. The page reports how many claims
reach it.

## 4. Company sheet (one row per report)
| Field | Values |
|---|---|
| `ai_pages` | number of pages that mention AI (from the script) |
| `usage_stats` | true if the report gives AI usage counts (users, use cases, tools) |
| `ai_strategy_section` | true if there is a section or chapter about AI strategy |
| `ai_risk_mentioned` | true if AI appears as a risk |
| `notes` | anything odd (report is a short review, AI only in remuneration, etc.) |

## 5. Hard rules for coders
- Read the whole page, not just the sentence with "AI". Figures in the same paragraph count only if the
  text links them to AI.
- One outcome reported in several places (CEO letter and strategy chapter) is one claim: keep the most
  specific page and list the others in `also_pages`.
- If unsure whether AI is the cause, leave it out and mention it in `doubts`.
- Never infer a number that is not printed.

## 6. Changes to this codebook
- After the first run the checkable rule had no test for bundling. SAP's 31% operating profit growth (p. 5), which the
  CEO letter credits to efficiency "including internal AI adoption", would have counted as a checkable AI result. The
  test "not bundled with other drivers" was added.
- Qualitative statements about plans were first allowed; they were removed after review (six claims).
- AI spending was excluded from the start; one claim that compares the cost of an AI tool (Merck, p. 30) was removed in
  review for that reason.
