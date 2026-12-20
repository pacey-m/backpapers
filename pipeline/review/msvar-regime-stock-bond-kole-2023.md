# Bear-Market Regime Stock-Bond Rotation (MSVAR-inspired) (`msvar-regime-stock-bond-kole-2023`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Moments, shocks and spillovers in Markov-switching VAR models (Erik Kole, Dick J.C. van Dijk, 2023). https://doi.org/10.1016/j.jeconom.2023.105474
- Found by: openalex (`doi:10.1016/j.jeconom.2023.105474`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes bull and bear regimes in stock and bond returns, so I implemented a regime-conditional stock/bond rotation using a price-based bear-market proxy instead of the paper's Markov-switching VAR estimation.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Loop over the history window to compute the hysteresis state (rolling 252-day max needs at least 252 sessions; start the state loop once available, initial state bull). Return the weights for the final state each day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review msvar-regime-stock-bond-kole-2023 --match yes` (or `--match no --note "..."`)
