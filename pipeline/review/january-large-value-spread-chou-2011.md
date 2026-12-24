# January Large-Cap Value-minus-Growth Spread (`january-large-value-spread-chou-2011`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: The value premium and the January effect (Julia Chou, Praveen Das, S. P. Uma Rao, 2011). https://doi.org/10.1108/03074351111134727
- Found by: openalex (`doi:10.1108/03074351111134727`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a January-only large-cap value premium. Style ETFs can proxy value minus growth, so the seasonal long-short can be tested with daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Monthly decision: if the decision date is in December (last session of December), return {IVE: 1, IVW: -1}. Otherwise return zero weights, which closes the position at the January month-end. If the data sample ends mid-January, hold the position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-large-value-spread-chou-2011 --match yes` (or `--match no --note "..."`)
