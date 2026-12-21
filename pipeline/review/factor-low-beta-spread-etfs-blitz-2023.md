# Factor-Level Low-Beta Spread on Factor ETFs (`factor-low-beta-spread-etfs-blitz-2023`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: The Cross-Section of Factor Returns (David C. Blitz, 2023). https://doi.org/10.3905/jpm.2023.1.556
- Found by: openalex (`doi:10.3905/jpm.2023.1.556#factor-level-low-beta-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Factor-level low-beta spread: Monthly, rank factor ETFs (MTUM, QUAL, VLUE, USMV, IWM, IWD, IWF) by trailing 252-day beta to SPY. Go long the lowest-beta third and short the highest-beta third, each leg dollar-neutral at 0.5 gross.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's factor-level low-beta effect can be approximated by ranking long-only factor ETFs on trailing beta to SPY and going long low-beta and short high-beta, which is testable with free daily prices. The signal (beta rank) differs from the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily simple returns on adjusted closes. SPY must have weight 0 always. With 7 assets, long 2 and short 2. Sort by (beta, ticker) for determinism.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review factor-low-beta-spread-etfs-blitz-2023 --match yes` (or `--match no --note "..."`)
