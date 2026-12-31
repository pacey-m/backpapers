# India Month-of-Year Seasonality (Long in September, November and December) (`india-month-april-december-bansal-2017`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: The Effect of Seasonality over Stock Exchanges in India (Ved Prakash Bansal, 2017). https://doi.org/10.48001/jbmis.2017.0401008
- Found by: openalex (`doi:10.48001/jbmis.2017.0401008`); text used: full text (https://qtanalytics.in/journals/index.php/JBMIS/article/download/736/446), read in memory, references and proofs removed (646 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper finds a month-of-year effect in Indian large-cap stocks, which can be traded at month-ends with a US-listed India ETF. It states no trading rule, so the long-or-cash translation of its significant months is ours.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Methodology and Data, p. 67); our own choice: INDA as the tradable proxy
- Rule 2: found in the paper (Text following Table 6, p. 72)
- Rule 3: found in the paper (Conclusion, p. 72); our own choice: Long only at full weight in the significant months, cash otherwise, no shorts
- Rule 4: our own choice: Monthly decision and execution timing

## Notes from extraction to coding
Use only the month of the decision date: weight 1.0 if it is 8, 10 or 11, else 0.0. No price history or warm-up is needed beyond INDA having a price. Return the target weight on every monthly call, so that at the end of November the position stays on for December and at the end of December it is closed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review india-month-april-december-bansal-2017 --match yes` (or `--match no --note "..."`)
