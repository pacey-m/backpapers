# Factor Timing with Characteristic-State Similarity (ETF factor spreads) (`state-similarity-factor-timing-kang-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Factor Timing with Characteristic-State Similarity (Yeonchan Kang, Doojin Ryu, 2026). https://doi.org/10.3905/jpm.2026.088
- Found by: openalex (`doi:10.3905/jpm.2026.088`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but the rule it describes (match the current factor state to similar past states and turn the returns that followed into factor weights) can be approximated with long-short ETF factor spreads and daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The state grid is anchored to the decision date: sessions t0, t0-5, t0-10, ... Each historical state needs 63 prior sessions and 5 following sessions up to t0. Outcomes are compounded daily factor-spread returns. Compute the median distance over historical states only (exclude the current state, which has distance 0). Guard against a zero bandwidth. Set the SPY weight to the net of the SPY legs. Return an empty or zero weight vector when there is insufficient history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review state-similarity-factor-timing-kang-2026 --match yes` (or `--match no --note "..."`)
