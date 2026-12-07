# Overnight-Only Holding of Commodity ETFs (`commodity-etf-overnight-wu-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Overnight and Daytime Returns in Commodity ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing? (Zhefan Wu, Eugene Pinsky, 2026). https://doi.org/10.3390/commodities5040026
- Found by: openalex (`doi:10.3390/commodities5040026`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core idea is to hold commodity ETFs only overnight (close to next open) and stay out during the trading day. The engine's intraday mode can test this on US-listed commodity ETFs. Only the abstract is available, so the fund list and weighting are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use two decision times per day: 'close-1' (go long 1/9 in each ETF) and '09:30' (go flat). On the very first day, start with the close-1 entry. On early-close days, 'close-1' should refer to one minute before that day's actual close. Include no position-sizing drift adjustment beyond resetting to 1/9 each evening.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: interface: decision time 09:30 is outside 09:31-16:00 (regular trading hours, US Eastern)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-etf-overnight-wu-2026 --match yes` (or `--match no --note "..."`)
