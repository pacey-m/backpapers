# Large-Cap to Small-Cap Next-Day Lead-Lag (`largecap-leadlag-smallcap-pannala-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: When Are Stock Markets Predictable? Evidence Across Time, Firm Size, and Market Development (Harshi Pannala, 2026). https://doi.org/10.67194/ajfys.v3i1.001
- Found by: openalex (`doi:10.67194/ajfys.v3i1.001`); text used: open-access PDF (https://ajfys.org/papers/211971fa-8510-4e36-a057-e103f43fa8b1.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a variance-ratio study, but its lead-lag regression (large-cap return today predicts small-cap return tomorrow) gives a simple tradable rule on SPY and IWM. It is implemented as a testable derivation with documented assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hold the previous weight when SPY's return is exactly 0. On the first decision, hold 0 until a nonzero SPY return appears. SPY must always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review largecap-leadlag-smallcap-pannala-2026 --match yes` (or `--match no --note "..."`)
