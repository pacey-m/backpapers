# Intangible Returns and Composite Equity Issuance (`intangible-returns-daniel-2006`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Market Reactions to Tangible and Intangible Information (Kent Daniel, Sheridan D. Titman, 2006). https://doi.org/10.1111/j.1540-6261.2006.00884.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2006.00884.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The intangible return needs firm accounting data (book value, earnings, cash flow or sales), and composite equity issuance needs market-capitalisation or share-count history. Adjusted closing prices cannot supply either, and a plain past-return reversal would test the tangible-plus-intangible mix the paper sets out to separate.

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
      `python -m pipeline review intangible-returns-daniel-2006 --match yes` (or `--match no --note "..."`)
