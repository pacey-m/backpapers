# Equal-Weight Rebalancing vs Buy-and-Hold Spread on S&P 500 Stocks (`ew-rebal-vs-bh-sp500-andreev-2026`)

- Outcome: **failed** on 2026-12-12 (AI-generated, unverified)
- Paper: Non-Extractability of the Rebalancing Premium (Maksim Aleksandrovich Andreev, Joseph Howden, 2026). https://doi.org/10.2139/ssrn.7718659
- Found by: ssrn (`doi:10.2139/ssrn.7718659#equity-large-cap-rebalancing-premium-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Equity large-cap rebalancing premium spread: Long an equal-weight, monthly-rebalanced basket of large US stocks and short a buy-and-hold basket with the same starting weights (the paper uses 122 large caps, 2007-2026). It could be tested on the S&P 500 members' largest names with the same yearly-reset construction.
- Model: claude-opus-5-5
- Decision: replicate. The equity rebalancing-premium spread needs only daily stock prices: hold an equal-weight basket rebalanced monthly and short a buy-and-hold basket with the same starting weights, reset each year. It can be run on the point-in-time S&P 500 members. It differs from the main cross-asset ETF entry in both instruments and asset class.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Store U and P0 in strategy state at each December month-end (or at the first decision date). The first decision of each basket returns all-zero weights. At later month-ends, compute targets only for names in U that are present with non-NaN prices. If the backtest starts mid-year, perform the reset at the first decision date and the next one at the following December month-end. If S is empty or the targets are undefined, return zero weights. The resulting net weights are tiny (per-name differences of order 1/N), which is expected.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ew-rebal-vs-bh-sp500-andreev-2026 --match yes` (or `--match no --note "..."`)
