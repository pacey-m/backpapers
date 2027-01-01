# Copying Corporate Insider Purchases After the Form 4 Filing (`congress-copy-buy-vaughan-2026`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Copying Congress after disclosure: a pre-specified event study of congressional purchases, 2020-2025 (Olayinka Vaughan, 2026). https://doi.org/10.5281/zenodo.24185823
- Found by: openalex (`doi:10.5281/zenodo.24185823#copying-corporate-insider-purchases`); text used: full text (https://zenodo.org/records/24560053/files/Vaughan_2026_Copying_Congress_After_Disclosure.pdf), read in memory, references and proofs removed (5,114 characters)
- One of several strategies in this paper: Copying corporate insider purchases: Buy US common stocks that officers and directors report buying on the open market (SEC Form 4), from the first trading day after filing, and hold for 62 trading days, equal-weighted by stock and rebalanced daily. The paper uses it as a positive control; it needs Form 4 filing data.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper forms and tests a portfolio that copies officers' and directors' open-market purchases, but its signal comes entirely from SEC Form 4 filings, which the engine does not have. It cannot be rebuilt from daily prices.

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
      `python -m pipeline review congress-copy-buy-vaughan-2026 --match yes` (or `--match no --note "..."`)
