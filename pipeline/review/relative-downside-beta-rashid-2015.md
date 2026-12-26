# Downside-minus-Upside Beta Long-Short in S&P 500 Stocks (`relative-downside-beta-rashid-2015`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Downside risk analysis of returns on the Karachi Stock Exchange (Abdul Rashid, Faiza Hamid, 2015). https://doi.org/10.1108/mf-09-2014-0245
- Found by: openalex (`doi:10.1108/mf-09-2014-0245#relative-downside-beta-downside-minus-upside`); text used: abstract only (no open full text)
- One of several strategies in this paper: Relative downside beta (downside minus upside): Monthly, on S&P 500 members, rank stocks by downside beta minus upside beta from 252 daily returns against SPY. Go long the top fifth and short the bottom fifth, which isolates the asymmetry from the overall level of beta.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The downside-minus-upside beta spread can be computed from daily prices of S&P 500 members and SPY. It isolates the asymmetry in market sensitivity, so it is a different signal from ranking on the level of downside beta.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Exclude SPY from the ranking columns. Compute m and s using the full 252-day means (not means over the down or up subset). The regressions have no intercept: each beta is just the ratio of sums on the selected days. Days with m exactly 0 fall in neither set. Skip a stock if either beta is not finite. The long and short legs cannot overlap because n is one fifth of the eligible count. Return an explicit zero or empty target (not 'no change') when fewer than 100 stocks are eligible.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review relative-downside-beta-rashid-2015 --match yes` (or `--match no --note "..."`)
