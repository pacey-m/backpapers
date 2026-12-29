# Buying Extreme Negative Funding Only Where No Distress Flags Show (`negative-funding-distress-dong-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: When Negative Funding Traps You: Distress Signals, Funding-Interval Compression, and the Limits of Crypto Carry — Evidence from Active and Delisted Perpetual Futures, 2020–2026 (Xia Dong, 2026). https://doi.org/10.5281/zenodo.25588406
- Found by: openalex (`doi:10.5281/zenodo.25588406`); text used: full text (https://zenodo.org/records/25588407/files/Dong_2026_Negative_Funding_Distress_v4.pdf), read in memory, references and proofs removed (1,437 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The entry signal is the funding rate of Binance USDT-margined perpetuals, and the distress screen also needs hourly mark and index prices, taker-buy volume and funding-interval history. The engine holds none of these, and daily spot closes cannot stand in for them without creating a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.12, annual return: 0.3196, annual vol: 0.2792
- Where: Table 4, Panel A (January 2020 to November 2026), Strategy A 'Exploratory Zero-Distress Filter (D = 0)', 1x, 5 bps one-way, uncapped: CAGR 31.96%, volatility 27.92%, Sharpe 1.12 (p. 6).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review negative-funding-distress-dong-2026 --match yes` (or `--match no --note "..."`)
