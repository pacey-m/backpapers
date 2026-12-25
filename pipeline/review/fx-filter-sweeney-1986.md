# Foreign Exchange Filter Rule (`fx-filter-sweeney-1986`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Beating the Foreign Exchange Market (Richard J. Sweeney, 1986). https://doi.org/10.1111/j.1540-6261.1986.tb04497.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1986.tb04497.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A filter rule on exchange rates needs only daily currency prices, which the engine provides for G10 pairs. Only the abstract is available, so the filter size, currency list and position convention are filled in from the classic filter-rule literature.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the state for each pair independently, using that pair's non-missing closes. Use >= and <= for the thresholds. The inversion 1/close applies only to the USD_XXX pairs, and their weight sign is negative when long the foreign currency. To decide on 'no change', compare which pairs currently have a non-zero position with which pairs should be long; do not rebalance merely because weights have drifted. The first decision with no positions and no long signals can return all zeros or no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-filter-sweeney-1986 --match yes` (or `--match no --note "..."`)
