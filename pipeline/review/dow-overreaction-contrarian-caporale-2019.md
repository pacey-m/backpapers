# Dow Overreaction Contrarian Rule (`dow-overreaction-contrarian-caporale-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: On stock price overreactions: frequency, seasonality and information content (Guglielmo Maria Caporale, Alex Plastun, 2019). https://doi.org/10.2139/ssrn.3198485
- Found by: openalex (`doi:10.2139/ssrn.3198485`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/15140326.2019.1692509?needAccess=true)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes detecting price overreactions on the Dow Jones index with a dynamic (rolling standard-deviation) threshold and says they imply profitable trading. That can be implemented as a contrarian rule on daily closes of a Dow ETF, with details filled in as assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track entry date from the position state. Needs at least 251 sessions of history before the first signal. Use the engine's position-entry info to exit after 2 sessions held; return no change otherwise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dow-overreaction-contrarian-caporale-2019 --match yes` (or `--match no --note "..."`)
