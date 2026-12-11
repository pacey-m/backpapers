# SPY 50/200-Session Moving-Average Crossover vs Cash (`spy-ma50-200-crossover-wu-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Win Rate and Net Profitability in Three Stock Market ETF Trading Rules (Jiale Wu, 2026). https://doi.org/10.2139/ssrn.7772938
- Found by: ssrn (`doi:10.2139/ssrn.7772938`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper times SPY against cash with simple price rules (a 200-session trend rule, a 50/200 moving-average crossover and 252-session momentum), all computable from SPY daily closes. Only the abstract is available, so the unstated details are filled with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Needs at least 200 sessions of history; the engine's warm-up before 2018 covers this. On the first decision, set the weight from the current signal state; after that, return 'no change' unless the state flips. A tie (50-session average equal to the 200-session average) counts as cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review spy-ma50-200-crossover-wu-2026 --match yes` (or `--match no --note "..."`)
