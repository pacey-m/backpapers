# Commodities Only When Monetary Policy Is Tightening (`fed-commodity-conover-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Is Now the Time to Add Commodities to Your Portfolio? (C. Mitchell Conover, Gerald R. Jensen, Robert R. Johnson, Jeffrey M. Mercer, 2010). https://doi.org/10.3905/joi.2010.19.3.010
- Found by: openalex (`doi:10.3905/joi.2010.19.3.010`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract gives a clear timing signal (hold commodities when the Fed is raising rates) that can be approximated with the T-bill yield on Yahoo and a broad commodity ETF. Only the abstract is available, so the details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop NaNs from ^IRX before taking monthly means. Near-zero or slightly negative yields are valid values; do not filter them out or compute returns on ^IRX. Compare with a small tolerance (for example >= 0.25 - 1e-9). The function is stateless: rebuild the regime from the visible window on every call. The first visible month may be partial, which is acceptable.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fed-commodity-conover-2010 --match yes` (or `--match no --note "..."`)
