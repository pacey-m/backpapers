# Model-Free Implied Skewness Long-Short (`mfis-implied-skew-ls-rehman-2020`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Risk-Neutral Skewness: Return Predictability and Its Sources (Zahid Rehman, Grigory Vilkov, 2020). https://doi.org/10.17605/osf.io/btvdh
- Found by: openalex (`doi:10.17605/osf.io/btvdh`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is model-free implied skewness built from the cross-section of individual stock option prices, and no free daily price series can approximate it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: The abstract only gives a spread of about 45 bp per month after risk adjustment; no Sharpe ratio.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review mfis-implied-skew-ls-rehman-2020 --match yes` (or `--match no --note "..."`)
