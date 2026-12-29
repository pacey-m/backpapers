# Weekly NIFTY Short Strangle, Closed over Weekends and Holidays (`weekend-flat-strangle-angarkhe-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Wings or Weekends? The Cost of Tail Protection for Weekly NIFTY Option Sellers (Ashish Angarkhe, 2026). https://doi.org/10.5281/zenodo.24580445
- Found by: openalex (`doi:10.5281/zenodo.24580445`); text used: full text (https://zenodo.org/records/24580446/files/Angarkhe_2026_Wings_or_Weekends.pdf), read in memory, references and proofs removed (2,866 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy sells weekly NIFTY index options, and its returns come from option premiums. Our data has no option prices, and trading an index or ETF proxy instead would be a different strategy.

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
      `python -m pipeline review weekend-flat-strangle-angarkhe-2026 --match yes` (or `--match no --note "..."`)
