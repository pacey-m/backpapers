# Winners-Minus-Losers Momentum in US, Developed and Emerging Markets (`wml-decay-ding-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Post-Publication Decay of Classic Asset-Pricing Factors: An Updated International Replication through 2026 (铭扬 丁, 2026). https://doi.org/10.5281/zenodo.24852975
- Found by: openalex (`doi:10.5281/zenodo.24852975`); text used: full text (https://zenodo.org/records/24852976/files/manuscript.pdf), read in memory, references and proofs removed (2,225 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Of the paper's five factors, momentum (WML) is the one that can be computed from prices alone, and it is the one the paper finds still works. It can be tested on S&P 500 stocks for the US and on country ETFs as loose proxies for the developed ex-US and emerging markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0499, annual vol: None
- Where: Table 1, US WML, post-publication window 1993-01 to 2026-09: gross annualised mean 4.99% (t = 1.73). This is the US factor only, not our three-region combination. Table 3 gives 2016-2026 means of 1.47% (US), 5.89% (developed ex-US) and 11.74% (emerging). No Sharpe ratio figures are printed.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction); our own choice: S&P 500 stocks and country ETFs as proxies, and the ETF lists
- Rule 2: found in the paper (Section 2, Data); our own choice: Month-end decision on adjusted closes
- Rule 3: found in the paper (Section 1, Introduction); our own choice: 12-month lookback skipping the latest month is not stated in the paper
- Rule 4: found in the paper (Section 1, Introduction); our own choice: 30% breakpoints and no size split
- Rule 5: found in the paper (Section 6, Limitations); our own choice: Equal weights within and across groups, one third of NAV per side per group
- Rule 6: our own choice: Holding until the next month-end without overlays, and the 10-instrument minimum

## Notes from extraction to coding
Universe is ["SP500"] plus the listed ETFs. The US group is every column that is not in either ETF list. Build month-end closes from the daily history (last available close of each calendar month); with the decision month-end as m, the score is close[m-1]/close[m-12]-1, so at least 13 month-end rows are needed. Count per side is int(floor(0.3*N + 1e-9)). Break ties deterministically (sort by score, then ticker). Make sure the sum of absolute weights does not exceed 2 through floating-point error (for example multiply the weights by 1 - 1e-9).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review wml-decay-ding-2026 --match yes` (or `--match no --note "..."`)
