# Crypto Beta Sort: Long High-Beta Coins, Short Low-Beta Coins (`crypto-beta-fama-1973`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Risk, Return, and Equilibrium: Empirical Tests (Eugene F. Fama, James D. MacBeth, 1973). https://doi.org/10.1086/260061
- Found by: openalex (`doi:10.1086/260061#crypto-beta-sort`); text used: abstract only (no open full text)
- One of several strategies in this paper: Crypto beta sort: Monthly, estimate each coin's beta to an equal-weighted crypto market from daily returns over the past 180 days, then go long the highest-beta third and short the lowest-beta third. Uses BTC-USD, ETH-USD, XRP-USD, LTC-USD, BCH-USD, ADA-USD, XLM-USD, TRX-USD, XMR-USD, DASH-USD, ETC-USD, ZEC-USD, DOGE-USD, BNB-USD and LINK-USD.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The beta-sort idea behind the paper's risk-return test can be applied to cryptocurrencies with daily closes alone. It uses a different asset class from the main stock entry, so its returns should differ.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns without forward-filling (for pandas, pct_change(fill_method=None)). The window is the last 181 rows of the price frame; if fewer rows are available, return all-zero weights. Coins with no data in the window are left out of the market average. Use the same ddof for covariance and variance, on the same set of days for each coin. Break beta ties by ticker in alphabetical order so the result is deterministic. With 9 to 15 eligible coins, k is 3 to 5.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-beta-fama-1973 --match yes` (or `--match no --note "..."`)
