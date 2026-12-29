# Crypto Perpetual Futures: Netted 50/50 Momentum and Funding Carry (`funding-carry-momentum-perp-dong-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Carry and Momentum in Cryptocurrency Perpetual Futures: Funding Crowding, Structural Regimes, and Multi-Factor Portfolio Construction (2020–2026) (Xia Dong, 2026). https://doi.org/10.5281/zenodo.25529039
- Found by: openalex (`doi:10.5281/zenodo.25529039`); text used: full text (https://zenodo.org/records/25529040/files/Dong_2026_Carry_and_Momentum_Crypto_Perpetuals.pdf), read in memory, references and proofs removed (1,861 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors' main strategy, a netted 50/50 mix of momentum and funding carry on Binance perpetuals, needs historical funding rates for its carry half, and our data has none. The momentum half uses only prices and is listed separately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.57, annual return: 0.4052, annual vol: 0.235
- Where: Table 2, Panel B, p. 7: Top-30 Netted 50/50 Mix (MOM + CARRY), February 2020 to November 2026, net of 5 bps one-way costs, funding included; annual return is the CAGR.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review funding-carry-momentum-perp-dong-2026 --match yes` (or `--match no --note "..."`)
