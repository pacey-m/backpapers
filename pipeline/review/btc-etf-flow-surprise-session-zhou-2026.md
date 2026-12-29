# Spot Bitcoin ETF Flow Surprises and Overnight Bitcoin Returns (`btc-etf-flow-surprise-session-zhou-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Spot Bitcoin ETF Flow Surprises and Bitcoin Price Adjustment Across Trading Sessions (Ningyu Zhou, Zhanat Zhussupova, Gulnara Shakirova, 2026). https://doi.org/10.55927/crypto.v5i2.10
- Found by: openalex (`doi:10.55927/crypto.v5i2.10`); text used: full text (https://journalcrypto.my.id/index.php/crypto/article/download/10/41), read in memory, references and proofs removed (3,305 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is the forecast error of a model of daily net dollar flows into US spot Bitcoin ETFs, which also uses trading volume and intraday realized volatility. Our data has no fund flows, and replacing them with a price-based proxy would test a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-etf-flow-surprise-session-zhou-2026 --match yes` (or `--match no --note "..."`)
