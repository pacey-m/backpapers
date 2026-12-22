# Size Premium: Long IWM / Short SPY Monthly Spread (`size-spread-iwm-spy-dimson-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Factor-Based Investing: The Long-Term Evidence (Elroy Dimson, Paul Marsh, Mike Staunton, 2017). https://doi.org/10.3905/jpm.2017.43.5.015
- Found by: openalex (`doi:10.3905/jpm.2017.43.5.015#size-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Size spread: Long IWM and short SPY at equal weights (a small-minus-large spread), rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The size premium (small minus large) can be tested as a static long IWM / short SPY spread with monthly rebalancing. Only the abstract is available, so the details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return the same weights {IWM: 0.5, SPY: -0.5} on every month-end decision date. No warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review size-spread-iwm-spy-dimson-2017 --match yes` (or `--match no --note "..."`)
