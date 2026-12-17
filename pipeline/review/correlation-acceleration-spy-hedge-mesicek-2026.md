# Correlation Acceleration Hedge of SPY via Sector ETF Correlations (`correlation-acceleration-spy-hedge-mesicek-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Advanced Quantitative Research in Strategy Dispersion, Correlation Dynamics, and Automated Research Pipelines (David Mesíček, 2026). https://doi.org/10.5281/zenodo.24089160
- Found by: openalex (`doi:10.5281/zenodo.24089160`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The second case study describes a correlation-acceleration signal across US sector ETFs used to hedge SPY. It can be built from daily closes, but only the abstract is available, so the details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
State persists between calls, so reconstruct it from the history or from the position held: the engine only provides the current weights and the entry date. Simplest approach: loop over the last ~580 sessions of history to replay the hysteresis state machine, requiring 120 sessions for C_long (start the loop at index 120). Before the first valid A, hold SPY long. The 40-session cap counts sessions since entering the defensive state. After the cap forces an exit, re-entry requires A to be above 0.15 again.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review correlation-acceleration-spy-hedge-mesicek-2026 --match yes` (or `--match no --note "..."`)
