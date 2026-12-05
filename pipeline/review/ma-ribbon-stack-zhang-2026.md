# Bullish Moving-Average Ribbon on S&P 500 Stocks (`ma-ribbon-stack-zhang-2026`)

- Outcome: **published** on 2026-12-05 (AI-generated, unverified)
- Paper: Testing the Premises Behind Popular Technical-Analysis Scripts under Pre-Registration (Henry Zhang, 2026). https://arxiv.org/abs/2612.02302
- Found by: arxiv (`arxiv:2612.02302#moving-average-ribbon`); text used: arXiv HTML (https://arxiv.org/html/2612.02302)
- One of several strategies in this paper: Moving-average ribbon: Daily, go long any name whose close is above its 5-day average, whose 5-day average is above its 20-day average, and whose close is above its 60-day average. The control rule is close above the 20-day average. Same 12-name universe, one-session holds.
- Model: claude-opus-5-5
- Decision: replicate. The moving-average ribbon rule needs only daily closes (5-, 20- and 60-day averages), so it can be computed directly. It is a trend-following stacking signal on S&P 500 stocks, a different signal family from the main entry's regression-channel pullback, which buys dips.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 1 reports only bps per session, not a Sharpe ratio: -7.67 bps in discovery and -7.18 bps in validation, split-adjusted, net of 5 bps per trade.

## Notes from extraction to coding
Use the last 60 rows of the price window per stock; drop stocks with any NaN in those 60 closes. Use strict inequalities. The first valid decision needs 60 sessions of history. Weights sum to 1 when at least one stock qualifies, otherwise return all zeros. The member set changes daily: give names that left the index weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-ribbon-stack-zhang-2026 --match yes` (or `--match no --note "..."`)
