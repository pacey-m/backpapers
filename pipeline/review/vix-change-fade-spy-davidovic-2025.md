# VIX-Change Contrarian on SPY (`vix-change-fade-spy-davidovic-2025`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: News Sentiment and Stock Market Dynamics: A Machine Learning Investigation (Milivoje Davidović, Jacqueline McCleary, 2025). https://doi.org/10.3390/jrfm18080412
- Found by: openalex (`doi:10.3390/jrfm18080412#vix-change-contrarian-on-spy`); text used: open-access PDF (https://www.mdpi.com/1911-8074/18/8/412/pdf?version=1753499557), read in memory
- One of several strategies in this paper: VIX-change contrarian on SPY: Daily: go long SPY after a day when ^VIX rose and short SPY after a day when ^VIX fell, fading VIX moves. ^VIX is used only as a signal, with weight 0. The paper finds this loses after costs, so it is a negative-result test.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's VIX-change contrarian rule (long the equity index after a VIX rise, short after a VIX fall) can be built directly from daily ^VIX and SPY closes. It is a negative-result test, but it is a clear tradable signal.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports Sharpe ratios after costs for the VIX contrarian strategy (Table 12, 1D, S&P 500: -2.8340 after costs, -0.2204 before), but its sign convention differs from ours, so we leave this null.

## Notes from extraction to coding
SPY weight is +1 or -1 each day, never 0. With ^VIX at weight 0 the sum of absolute weights is 1. On the first day, compute the change from the previous close. Skip the decision if either close is missing, keeping the previous weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-change-fade-spy-davidovic-2025 --match yes` (or `--match no --note "..."`)
