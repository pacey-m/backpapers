# Daily Dollar-Neutral Funding-Rate Carry in Crypto Perpetuals (`negative-funding-distress-dong-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: When Negative Funding Traps You: Distress Signals, Funding-Interval Compression, and the Limits of Crypto Carry — Evidence from Active and Delisted Perpetual Futures, 2020–2026 (Xia Dong, 2026). https://doi.org/10.5281/zenodo.25588406
- Found by: openalex (`doi:10.5281/zenodo.25588406#daily-dollar-neutral-funding-carry`); text used: full text (https://zenodo.org/records/25588407/files/Dong_2026_Negative_Funding_Distress_v4.pdf), read in memory, references and proofs removed (1,437 characters)
- One of several strategies in this paper: Daily dollar-neutral funding carry: Strategy B: at 00:00 UTC each day, form a dollar-neutral long-short book of Binance USDT-margined perpetuals sorted on funding rates, collecting the funding spread. It needs funding-rate history.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is each Binance perpetual's funding rate, and most of the return is the funding payments themselves. Our data holds neither, and daily spot crypto prices cannot reconstruct them.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.57, annual return: 0.1704, annual vol: None
- Where: Table 5, Panel A, p. 7: Daily Base Carry with 5 bps fee and zero market impact, 2,395 continuous days (annual return is CAGR). The gross version has Sharpe 0.95; versions with market impact are negative.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review negative-funding-distress-dong-2026 --match yes` (or `--match no --note "..."`)
