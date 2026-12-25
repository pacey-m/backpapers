# Time-Consistent Mean-Variance Timing with a Mean-Reverting Price of Risk (`dynmv-basak-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Dynamic Mean-Variance Asset Allocation (Suleyman Basak, Georgy Chabakauri, 2010). https://doi.org/10.1093/rfs/hhq028
- Found by: openalex (`doi:10.1093/rfs/hhq028`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is mainly theory, but it gives an explicit time-consistent mean-variance stock allocation under a time-varying, mean-reverting market price of risk, which can be run as a market-timing rule on daily prices. Only the abstract is available, so the calibration and the predictor are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end values are the last available close in each calendar month up to the decision date. Forward-fill ^IRX over missing days before sampling. ^IRX is a yield level, so do not compute returns from it. Set its target weight to 0. The filter is recomputed from scratch at every decision, so it needs no stored state. With fewer than 30 but at least 24 returns, use all of them.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dynmv-basak-2010 --match yes` (or `--match no --note "..."`)
