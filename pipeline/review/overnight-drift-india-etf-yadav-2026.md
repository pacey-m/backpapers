# Overnight Drift on an India ETF (INDA) (`overnight-drift-india-etf-yadav-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Overnight Drift and Intraday Reversal in Indian Equities: Post-2020 Persistence, Volatility Regimes, and Global Spillover (2007-2026) (Dhanesh Yadav, 2026). https://doi.org/10.2139/ssrn.7808202
- Found by: ssrn (`doi:10.2139/ssrn.7808202`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The core idea, holding only overnight and staying flat during the day, can be tested on a US-listed India ETF with intraday bars. The paper's own Indian index open and close data are not available, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract only: NIFTY 50 overnight gain about +23% per year after 2020 and daytime about -8.4%; not a Sharpe figure.

## Notes from extraction to coding
Two decision times per day: 'close-1' goes long 1.0 INDA (fills at the close), 09:30 sets weight 0 (fills at 09:31). The first decision of the day flattens any carried position. Costs apply twice per day, as in the engine.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: interface: decision time 09:30 is outside 09:31-16:00 (regular trading hours, US Eastern)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review overnight-drift-india-etf-yadav-2026 --match yes` (or `--match no --note "..."`)
