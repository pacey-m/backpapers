# Turn-of-Month Size Spread (IWM minus SPY) (`tom-size-spread-iwm-spy-aharon-2019`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Size Effect Is Alive and Well, and Hiding behind Calendar Anomalies (David Y. Aharon, Mahmoud Qadan, 2019). https://doi.org/10.3905/jpm.2019.1.088
- Found by: openalex (`doi:10.3905/jpm.2019.1.088#turn-of-month-size-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Turn-of-month size spread: Daily rebalance: long IWM and short SPY from the last session of the month through the third session of the next month, flat otherwise.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but the turn-of-the-month effect combined with a size spread can be built from daily IWM and SPY closes. It uses a calendar trigger different from the main halloween-size-spread entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify the last session of each month from the date index (next session has a different month). Sessions 1-3 of the month are the first three trading days in the index for that month. Because the history may start mid-month, only count sessions when the month's first session is present. Output target weights every day (0 outside the window).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-size-spread-iwm-spy-aharon-2019 --match yes` (or `--match no --note "..."`)
