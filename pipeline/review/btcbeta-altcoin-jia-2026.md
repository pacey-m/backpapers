# Low-minus-High Bitcoin Beta across Altcoins (`btcbeta-altcoin-jia-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Identifying the Disruption Premium: Evidencing the Role of Retail Investor Biases in the Chinese Market (Boxiang Jia, John W. Goodell, Dehua Shen, 2026). https://doi.org/10.1111/jifm.70023
- Found by: openalex (`doi:10.1111/jifm.70023#bitcoin-beta-sort-across-altcoins`); text used: abstract only (no open full text)
- One of several strategies in this paper: Bitcoin-beta sort across altcoins: Monthly, rank large non-bitcoin crypto pairs (e.g. ETH-USD, XRP-USD, LTC-USD, BCH-USD, ADA-USD, XLM-USD, TRX-USD, XMR-USD) by their sensitivity to BTC-USD returns over a short trailing daily window. Go long the low-beta group and short the high-beta group, with BTC-USD used as the signal only.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's signal (sensitivity to bitcoin returns, with high sensitivity earning less) can be computed from free daily crypto prices. Applying it across altcoins trades a different market from the Chinese-stock setting, so it is not a near-copy of the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use calendar-day crypto sessions. Take the last 31 rows of the price window and require no NaN for the coin and BTC in them; do not forward-fill. If BTC return variance is zero or BTC data is incomplete, return all-zero weights. With 15 eligible coins, k = 5 and each position is +/-10%. The first decision can be at 2017-12-31, since most coins have data from 2017-11-09.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btcbeta-altcoin-jia-2026 --match yes` (or `--match no --note "..."`)
