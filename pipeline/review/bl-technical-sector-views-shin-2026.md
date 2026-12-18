# Black-Litterman Sector Rotation with Technical-Indicator Views (`bl-technical-sector-views-shin-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: AI-generated Investor Views and Portfolio Performance: Evidence from Black-litterman Optimization (Seunghun Shin, Eunseo Jeon, Sangyoon Park, Seungjong Roh, 2026). https://doi.org/10.2139/ssrn.7691358
- Found by: ssrn (`doi:10.2139/ssrn.7691358`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The LLM view generator cannot be reproduced, but its technical-indicator-only variant can be approximated with deterministic price-based relative sector views fed into a Black-Litterman optimisation on sector ETFs. This is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pandas and numpy only. Use pinv or a small ridge for the matrix inverses. If fewer than 253 sessions of history are available, hold equal weights. Cap-and-renormalise loop: cap at 0.3, redistribute the excess pro rata to uncapped names, and stop after at most 10 iterations.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bl-technical-sector-views-shin-2026 --match yes` (or `--match no --note "..."`)
