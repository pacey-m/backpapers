# CBRT Policy Surprises and a Five-Session BIST 100 Long-or-Cash Rule (`cbrt-surprise-bist-turkcan-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Monetary Policy Surprises and Borsa Istanbul: Return Predictability, Volatility Forecasting and Economic Value (2023–2025) (Demir Turkcan, 2026). https://doi.org/10.5281/zenodo.24758724
- Found by: openalex (`doi:10.5281/zenodo.24758724`); text used: full text (https://zenodo.org/records/24758725/files/Monetary_Policy_Surprises_and_Borsa_Istanbul_2023-2025.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is the announced CBRT repo rate minus the rate expected in a Turkish survey of market participants, and our data holds neither those expectations nor a decision history. Daily prices cannot reconstruct the surprise, and substituting a price-based signal would be a different strategy.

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
      `python -m pipeline review cbrt-surprise-bist-turkcan-2026 --match yes` (or `--match no --note "..."`)
