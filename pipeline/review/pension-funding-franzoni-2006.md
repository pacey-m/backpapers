# Pension Plan Funding Status (`pension-funding-franzoni-2006`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Pension Plan Funding and Stock Market Efficiency (Francesco A. Franzoni, José María García Marín, 2006). https://doi.org/10.1111/j.1540-6261.2006.00859.x
- Found by: openalex (`doi:10.2139/ssrn.590683`); text used: open-access PDF (https://repositori.upf.edu/bitstreams/2e0bfca7-2f7f-4d46-befb-3acb0dd67a9f/download), read in memory, references and proofs removed (4,335 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is each company's pension plan assets minus its projected benefit obligation, divided by market value. These are firm-level accounting disclosures (Compustat) that no free daily price series can provide or reasonably approximate.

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
      `python -m pipeline review pension-funding-franzoni-2006 --match yes` (or `--match no --note "..."`)
