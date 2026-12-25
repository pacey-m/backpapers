# Short-Horizon Momentum Across International Stock Markets (`country-momentum-chan-2000`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Profitability of Momentum Strategies in the International Equity Markets (Kalok Chan, Allaudeen Hameed, Wilson H.S. Tong, 2000). https://doi.org/10.2307/2676188
- Found by: openalex (`doi:10.2307/2676188`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core signal is cross-sectional momentum across national stock markets, which can be tested with US-listed country ETFs and daily closes. Only the abstract is available, so the parameters are standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Week-end closes: group the price history by calendar week and take the last session in each; the current decision date is the latest week-end. At least 8 week-end observations are needed (four cohorts, each with a four-week lookback); return zero weights until then. Compute each cohort only from ETFs with non-missing closes at both ends of its window; an ETF absent from a cohort counts as weight 0 in the four-cohort average. Do not forward-fill over long gaps.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-momentum-chan-2000 --match yes` (or `--match no --note "..."`)
