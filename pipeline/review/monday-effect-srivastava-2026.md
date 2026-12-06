# Avoid-Monday Rule on Seven Equity Markets (`monday-effect-srivastava-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: Monday Blues in Global Stock Markets: An Empirical Study of Seven Equity Indices from 2021 to 2025 (Arshiya Srivastava, 2026). https://doi.org/10.68387/asjsr202610041152
- Found by: openalex (`doi:10.68387/asjsr202610041152`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper tests a calendar anomaly, the Monday or weekend effect, in seven equity indices. Its implied trading rule, stepping out of equities over the Monday return window, can be computed from daily closes of country ETFs, so it is replicated even though the paper itself finds no significant effect.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Determine the weekday from the decision date's timestamp (Thursday = 3, Friday = 4 in pandas dayofweek). Return 'no change' on Monday, Tuesday and Wednesday so that no extra trades occur. If the Thursday exit and the Friday re-entry ever fall on consecutive decision dates whose executions collapse into one, just follow the rule as written. INDA has prices from 2012, so all tickers cover the full backtest. Expect about 2 units of turnover per week, which costs about 5% a year at 5 bps per unit traded.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-effect-srivastava-2026 --match yes` (or `--match no --note "..."`)
