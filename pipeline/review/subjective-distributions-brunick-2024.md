# Option-Implied Subjective Distributions for a Tactical Derivative Overlay (`subjective-distributions-brunick-2024`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: Subjective Distributions for Tactical Asset Allocation (Gerard Brunick, Robert L. Harlow, 2024). https://doi.org/10.3905/jpm.2024.1.650
- Found by: openalex (`doi:10.3905/jpm.2024.1.650`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The method builds return distributions from option prices, adjusts them with the investor's own views and trades a derivative overlay. It needs options data and discretionary views, and the abstract gives no price-based signal that could stand in for them.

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
      `python -m pipeline review subjective-distributions-brunick-2024 --match yes` (or `--match no --note "..."`)
