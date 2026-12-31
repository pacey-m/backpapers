# Capacity Overhang Long-Short (Stochastic Frontier) (`capacity-overhang-ls-aretz-2018`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Real Options Models of the Firm, Capacity Overhang, and the Cross Section of Stock Returns (Kevin Aretz, Peter F. Pope, 2018). https://doi.org/10.1111/jofi.12617
- Found by: openalex (`doi:10.1111/jofi.12617`); text used: full text (https://eprints.lse.ac.uk/85963/1/Pope_Real%20options%20models_2018.pdf), read in memory, references and proofs removed (20,235 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is a stochastic frontier estimate built from each firm's balance sheet and income statement (PP&E, intangibles, sales, costs, losses). Our data holds only prices, so it cannot be computed, and a price-only substitute would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.1246, annual vol: None
- Where: Table II, LS95-05 column of mean excess returns: value-weighted univariate sort, January 1972 to December 2013. The paper reports -12.46% a year for high minus low overhang (t = -4.20); the sign is reversed here to match the traded direction (long low, short high), and the figure is before costs. No Sharpe ratio is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review capacity-overhang-ls-aretz-2018 --match yes` (or `--match no --note "..."`)
