# Long-Term Currency Momentum (12-Month) in the G10 (`carry-momentum-combo-g10-nucera-2021`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Currency Risk Premia Redux (Federico Nucera, Lucio Sarno, Gabriele Zinna, 2024). https://doi.org/10.1093/rfs/hhad049
- Found by: openalex (`doi:10.1093/rfs/hhad049#g10-long-term-currency-momentum`); text used: full text (https://www.repository.cam.ac.uk/bitstreams/9a6c78e9-f99e-47c8-842a-9d2568e1857c/download), read in memory, references and proofs removed (8,624 characters)
- One of several strategies in this paper: G10 long-term currency momentum: Each month-end, sort the nine G10 currencies against the dollar into five portfolios on their past 12-month excess return; hold the top portfolio long and the bottom one short, equal-weighted, for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper builds a long-term (1-year past return) currency momentum strategy as one of its nine sorted-portfolio strategies, with a top-minus-bottom spread. It can be computed from daily G10 exchange rates and interest-rate differences.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Introduction, p. 4); our own choice: Restricting to the nine G10 currencies against the dollar
- Rule 2: found in the paper (Footnote 4, p. 5); our own choice: Excess-return form of the past return, no skipped month, and how the interest differential is taken
- Rule 3: found in the paper (Section 2.2, p. 15); our own choice: Portfolio sizes 2,2,1,2,2 and tie-breaking
- Rule 4: found in the paper (Section 2.2, p. 15)
- Rule 5: found in the paper (Section 3.1, p. 17); our own choice: The absence of stops and scaling follows from the paper stating none

## Notes from extraction to coding
Compute each currency's value in USD (the pair price for XXX_USD, 1/price for USD_XXX). Use the last available close of each calendar month, so 13 month-end points are needed; return no positions until they exist. The engine's differential is annual and per pair (base minus quote, to be confirmed against the engine), so negate it for USD_XXX pairs to get foreign minus US. Skip a currency with missing data; with fewer than nine, still take two on each side if at least four are available. Gross exposure is exactly 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-momentum-combo-g10-nucera-2021 --match yes` (or `--match no --note "..."`)
