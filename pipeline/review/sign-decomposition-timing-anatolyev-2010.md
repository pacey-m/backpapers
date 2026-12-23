# Return Decomposition: Dynamic Sign Forecast Timing on SPY (`sign-decomposition-timing-anatolyev-2010`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Modeling Financial Return Dynamics via Decomposition (Stanislav Anatolyev, Nikolay Gospodinov, 2010). https://doi.org/10.1198/jbes.2010.07017
- Found by: openalex (`doi:10.1198/jbes.2010.07017`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes forecasting the direction of excess returns (and their magnitude) from sign and absolute-value dynamics, which can be turned into a tradable sign-forecast rule on daily closes. Details are filled in with standard choices, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample the daily closes to weekly using the last session of each week. Use the second-to-last full week as the label for s_t only up to the decision date (no lookahead). If the logistic fit fails to converge or fewer than 52 weekly observations exist, return weight 0. Intercept is not penalised.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sign-decomposition-timing-anatolyev-2010 --match yes` (or `--match no --note "..."`)
