# Long-Short 100-Day Channel Midpoint Breakout on S&P 500 Stocks (`channel-breakout-sp500-ls-szakmary-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Trend‐Following Trading Strategies in U.S. Stocks: A Revisit (Andrew C. Szakmary, Mary Carol Lancaster, 2015). https://doi.org/10.1111/fire.12065
- Found by: openalex (`doi:10.1111/fire.12065#channel-breakout-on-s-p-500-stocks`); text used: abstract only (no open full text)
- One of several strategies in this paper: Channel breakout on S&P 500 stocks: Monthly, long each S&P 500 stock whose close is at or above its trailing 100-day high-low channel midpoint upper half and short those in the lower half, equal-weighted, 50% per side.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The channel-breakout trend rule can be computed from daily closes of S&P 500 members, long-short and equal-weighted, so it is testable with the engine. It is implemented from the abstract and task description only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 100 rows of closes per stock, including the decision date. Drop columns with any NaN in that window. Equal weights within each side. With a monthly rebalance, returning the full target weight vector is fine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review channel-breakout-sp500-ls-szakmary-2015 --match yes` (or `--match no --note "..."`)
