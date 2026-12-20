# Trend Following on the Filtered Bull-Market Probability (Regime Switching) (`regime-switch-trend-spy-dai-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Trend Following Trading under a Regime Switching Model (Min Dai, Qi Zhang, Qiji Jim Zhu, 2010). https://doi.org/10.1137/090770552
- Found by: openalex (`doi:10.1137/090770552`); text used: abstract only (open-access PDF: HTTP 403 for https://epubs.siam.org/doi/pdf/10.1137/090770552)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a trend-following rule that buys and sells on the filtered probability of a bull market, using two thresholds. This can be implemented from daily prices with a standard two-state Bayesian filter and fixed assumed parameters.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Recompute the filter from the first available bar of the window on every call (deterministic). Use the 60-day rolling std up to each date, with a minimum of 20 observations (use a 20-day window before that). The initial position is flat. State 'no change' when p lies between the thresholds. Weights are 0 or 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review regime-switch-trend-spy-dai-2010 --match yes` (or `--match no --note "..."`)
