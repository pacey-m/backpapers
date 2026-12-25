# Crypto Single-Index Cut-off Portfolio against Bitcoin (`sim-crypto-cutoff-nischitha-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: RISK-RETURN ANALYSIS FOR CONSTRUCTING AN OPTIMAL PORTFOLIO OF INDIAN ENERGY, PHARMACEUTICAL AND UTILITY STOCKS: AN APPLICATION OF SHARPE'S SINGLE INDEX MODEL (Nischitha S, Manoj Kumara N V., 2026). https://doi.org/10.5281/zenodo.25564389
- Found by: openalex (`doi:10.5281/zenodo.25564389#single-index-model-cut-off-portfolio-on-crypto`); text used: abstract only (no open full text)
- One of several strategies in this paper: Single Index Model cut-off portfolio on crypto: Apply the same excess return-to-beta ranking, cut-off and weights monthly to large Yahoo crypto pairs (ETH-USD, XRP-USD, LTC-USD, BCH-USD, ADA-USD, XLM-USD, TRX-USD, XMR-USD, DASH-USD, ETC-USD), with BTC-USD as the market index and a trailing window short enough to start early. The coin list has survivorship bias.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The Single Index Model ranking, cut-off and weighting rule needs only daily closes and a market proxy, so it can be applied to large crypto pairs with BTC-USD as the index. It trades a different asset class from the main stock entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe is the 11 pairs; BTC-USD weight is always 0. Take the last 46 rows of the price window and drop any coin with a NaN among them (do not forward-fill over missing history). If there are fewer than 46 rows, or BTC has a NaN or zero variance, return all zeros. The first intended decision is 2017-12-31, which has enough data because most coins start on 2017-11-09. Break ERB ties by ticker order. Coins not selected get weight 0. If the sum of Z is not positive (numerical edge case), hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sim-crypto-cutoff-nischitha-2026 --match yes` (or `--match no --note "..."`)
