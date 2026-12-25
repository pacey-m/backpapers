# Accrual and Cash-Flow Mispricing across the Firm Life Cycle (`lifecycle-accruals-hribar-2015`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: The Mispricing of Cash Flows and Accruals at Different Life‐Cycle Stages (Paul Hribar, Nir Yehuda, 2015). https://doi.org/10.1111/1911-3846.12117
- Found by: openalex (`doi:10.1111/1911-3846.12117`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy sorts individual stocks on accruals and free cash flow within firm life-cycle stages, all of which come from financial statements. Daily prices cannot approximate these signals.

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
      `python -m pipeline review lifecycle-accruals-hribar-2015 --match yes` (or `--match no --note "..."`)
