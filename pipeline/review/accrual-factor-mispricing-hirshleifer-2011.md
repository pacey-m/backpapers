# Accrual Factor (CMA): Long Low-Accrual, Short High-Accrual Stocks (`accrual-factor-mispricing-hirshleifer-2011`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: The Accrual Anomaly: Risk or Mispricing? (David A. Hirshleifer, Kewei Hou, Siew Hong Teoh, 2012). https://doi.org/10.1287/mnsc.1100.1289
- Found by: openalex (`doi:10.1287/mnsc.1100.1289`); text used: full text (https://mpra.ub.uni-muenchen.de/5173/1/MPRA_paper_5173.pdf), read in memory, references and proofs removed (4,904 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy ranks individual stocks on operating accruals computed from balance-sheet and income-statement items, and our data holds only prices. A price-based substitute would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Section 3 and Table 1 of the 2007 working paper give CMA only in monthly terms (July 1967 to December 2005): Sharpe ratio 0.159, mean 0.27% and standard deviation 1.70%. No annualised figures are reported.

## Notes from extraction to coding
No code is needed. The entry was written from the March 2007 working paper (MPRA 5173), not the journal version. The year is set to 2012, the later candidate, as the article appeared online in 2011 and, to my knowledge, in a 2012 journal issue; a person should check this.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review accrual-factor-mispricing-hirshleifer-2011 --match yes` (or `--match no --note "..."`)
