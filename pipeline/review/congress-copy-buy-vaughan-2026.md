# Copying Disclosed Congressional Stock Purchases (`congress-copy-buy-vaughan-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Copying Congress after disclosure: a pre-specified event study of congressional purchases, 2020-2025 (Olayinka Vaughan, 2026). https://doi.org/10.5281/zenodo.24185823
- Found by: openalex (`doi:10.5281/zenodo.24185823`); text used: full text (https://zenodo.org/records/24560053/files/Vaughan_2026_Copying_Congress_After_Disclosure.pdf), read in memory, references and proofs removed (5,114 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The only signal is which stocks House members, their spouses or dependents reported buying, and on what date the report was disclosed. Our price data holds no congressional filings, and another signal would be a different strategy.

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
