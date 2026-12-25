# Small-Cap Value minus Growth Spread, Non-January Months (`small-value-growth-nonjan-spread-chou-2011`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: The value premium and the January effect (Julia Chou, Praveen Das, S. P. Uma Rao, 2011). https://doi.org/10.1108/03074351111134727
- Found by: openalex (`doi:10.1108/03074351111134727#small-cap-value-minus-growth-outside-january`); text used: abstract only (no open full text)
- One of several strategies in this paper: Small-cap value-minus-growth outside January: Long IJS (small-cap value) and short IJT (small-cap growth) from the end of January to the end of December, flat in January. Rebalanced monthly. This follows the paper's finding that the small-stock value premium appears only in non-January months.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says the small-cap value premium appears only outside January, which can be tested with a long IJS / short IJT spread that is flat in January. This is a different instrument set and a different season from the main large-cap January entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Only month-end decisions. Weights: Jan-Nov month-ends give IJS +0.5 and IJT -0.5; December month-end gives both 0. Use calendar month of the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review small-value-growth-nonjan-spread-chou-2011 --match yes` (or `--match no --note "..."`)
