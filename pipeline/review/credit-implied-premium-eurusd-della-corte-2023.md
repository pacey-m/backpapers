# Credit-Implied Risk Premium Timing of EUR/USD (`credit-implied-premium-eurusd-della-corte-2023`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: A Credit-Based Theory of the Currency Risk Premium (Pasquale Della Corte, Alexandre Jeanneret, Ella Patelli, 2023). https://doi.org/10.1016/j.jfineco.2023.06.002
- Found by: openalex (`doi:10.1016/j.jfineco.2023.06.002`); text used: full text (https://spiral.imperial.ac.uk/server/api/core/bitstreams/84c3d758-815d-40dd-8d1a-0c8ca2329666/content), read in memory, references and proofs removed (6,374 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors' main strategy forecasts EUR/USD each week from the gap between dollar- and euro-denominated sovereign CDS premia of 16 eurozone countries. These are IHS Markit quotes that free daily data do not carry, and any substitute signal would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.55, annual return: 0.064, annual vol: 0.1039
- Where: Table 11, Panel A (debt-weighted CRP), row CRP under unconstrained predictability: weekly out-of-sample forecasts, August 2011 to April 2019, before transaction costs. The Sortino ratio is 0.97, against a Sharpe ratio of 0.26 for the driftless random walk benchmark.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review credit-implied-premium-eurusd-della-corte-2023 --match yes` (or `--match no --note "..."`)
