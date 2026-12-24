# Repurchase Timing Profits by Ownership Structure and Liquidity (`repurchase-timing-ownership-decesari-2010`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: The Effects of Ownership and Stock Liquidity on the Timing of Repurchase Transactions (Amedeo De Cesari, Susanne K. Espenlaub, Arif Khurshed, Michael Simkovic, 2012). https://doi.org/10.1016/j.jcorpfin.2012.06.004
- Found by: openalex (`doi:10.1016/j.jcorpfin.2012.06.004`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is each company's monthly open-market repurchase volume and prices, combined with institutional and insider ownership and stock liquidity. None of that is in free daily price data, and the abstract describes no price-only trading rule to derive.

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
      `python -m pipeline review repurchase-timing-ownership-decesari-2010 --match yes` (or `--match no --note "..."`)
