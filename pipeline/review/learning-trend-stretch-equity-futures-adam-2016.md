# Learning-Based Trend plus Long-Horizon Stretch Rule on Equity Index Futures (`learning-trend-stretch-equity-futures-adam-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Stock Market Volatility and Learning (Klaus Adam, Albert Marcet, Juan Pablo Nicolini, 2016). https://doi.org/10.1111/jofi.12364
- Found by: openalex (`doi:10.1111/jofi.12364#equity-index-futures-learning-rule`); text used: abstract only (no open full text)
- One of several strategies in this paper: Equity index futures learning rule: The same momentum plus long-horizon stretch rule (12m trend, flat if 3-year run-up above 60%, long if 3-year decline below -20%) applied to ES=F, NQ=F, RTY=F and YM=F with equal weights, rebalanced monthly. It uses returns built from the back-adjusted futures prices.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's momentum plus long-horizon mean-reversion idea can be tested as a monthly long/flat rule on four equity-index futures, using returns from the back-adjusted prices. It uses futures rather than the main entry's SPY, so its returns differ.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end sessions. Compute ratios from the back-adjusted price series only, never price levels. A market is flat when the 630-session history is not available. Weights are 0.25 per long market, and the remainder stays in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review learning-trend-stretch-equity-futures-adam-2016 --match yes` (or `--match no --note "..."`)
