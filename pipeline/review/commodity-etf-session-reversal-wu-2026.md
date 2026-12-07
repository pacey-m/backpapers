# Commodity ETF Session Reversal (Overnight vs Daytime) (`commodity-etf-session-reversal-wu-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Overnight and Daytime Returns in Commodity ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing? (Zhefan Wu, Eugene Pinsky, 2026). https://doi.org/10.3390/commodities5040026
- Found by: openalex (`doi:10.3390/commodities5040026#session-reversal-in-commodity-etfs`); text used: abstract only (no open full text)
- One of several strategies in this paper: Session reversal in commodity ETFs: On the same nine commodity ETFs, each ETF takes a position in the next session (overnight or daytime) opposite to the sign of its return over the previous session: long after a down session, short after an up session. Trades at the open and the close, intraday.
- Model: claude-opus-5-5
- Decision: replicate. The session-reversal rule (trade against the sign of the previous overnight or daytime return) needs only open and close prices of US-listed commodity ETFs, which the intraday engine provides. Its signal differs from the main entry's static overnight-long rule, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use two decision times: '09:30' and 'close-1'. At 09:30 the previous session's close is the close of the last 1-minute bar of the prior trading day. At close-1, today's open is the open of the 09:30 bar. Each ETF is computed independently. If an ETF has no bar at the decision time, use the last available price; if the needed prices are missing, set that ETF's weight to 0. On the very first decision with no prior session, return weights of 0. Return the full weight vector at each decision so the engine trades only the differences.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-etf-session-reversal-wu-2026 --match yes` (or `--match no --note "..."`)
