# Commodity Trend-Following as a Weighted Sum of Past Daily Returns (`weighted-return-trend-commodity-boos-2022`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Tracking speculative trading (Dominik Boos, Linus Grob, 2022). https://doi.org/10.1016/j.finmar.2022.100774
- Found by: openalex (`doi:10.1016/j.finmar.2022.100774`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1386418122000635/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper estimates the trend signals of managed futures funds in commodities. From the abstract, the implementable idea is a multi-horizon trend-following rule on commodity futures, which can be tested on CME daily settlement prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily returns computed from the back-adjusted front-contract series. The sum of absolute weights must not exceed 2: scale down if it does. Normalise the weights w_k so that sum |w_k| = 1 before use. Skip a market if it has fewer than 250 returns, and treat its weight as 0. Compute the z-score so that z is dimensionless: S is a weighted average daily return, so divide by the 60-day daily standard deviation (no annualisation needed).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weighted-return-trend-commodity-boos-2022 --match yes` (or `--match no --note "..."`)
