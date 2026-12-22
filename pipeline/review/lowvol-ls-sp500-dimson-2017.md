# Low-Volatility Long-Short Terciles on S&P 500 Stocks (Dimson-Marsh-Staunton) (`lowvol-ls-sp500-dimson-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Factor-Based Investing: The Long-Term Evidence (Elroy Dimson, Paul Marsh, Mike Staunton, 2017). https://doi.org/10.3905/jpm.2017.43.5.015
- Found by: openalex (`doi:10.3905/jpm.2017.43.5.015#low-volatility-long-short`); text used: abstract only (no open full text)
- One of several strategies in this paper: Low-volatility long-short: S&P 500 members ranked on trailing 252-session daily return volatility; long the lowest-vol third and short the highest-vol third, equal weight, monthly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The low-volatility factor can be computed from daily closes of S&P 500 members. It is a different signal from this paper's main momentum entry, so a long-short tercile implementation is testable from the abstract's description.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the ~700-session window provided. Drop stocks with NaNs in the last 252 returns. Use at least 30 eligible stocks, otherwise hold the prior target. Weights sum to zero net, gross 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lowvol-ls-sp500-dimson-2017 --match yes` (or `--match no --note "..."`)
