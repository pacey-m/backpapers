# Buy SPY When VIX Closes Above 30 (20-Day Hold) (`vix30-dip-buy-spy-klimsa-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Buying the Dip versus Holding and Trend Following: Evidence from the S&P 500, 1999-2026 (Jan Klimša, 2026). https://doi.org/10.2139/ssrn.7813878
- Found by: ssrn (`doi:10.2139/ssrn.7813878#vix-above-30-dip-buy`); text used: abstract only (no open full text)
- One of several strategies in this paper: VIX above 30 dip buy: Buy SPY when ^VIX closes above 30 (signal only) and exit after a fixed 20-session holding period or when VIX falls below 20; otherwise cash; daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The VIX>30 dip-buy rule can be computed from daily closes of ^VIX (signal only) and SPY. It is a distinct entry/exit rule with a roughly 5-10% invested time share, so it differs from the main entry and from buy and hold.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
State: track the entry date while long. If the position is held and neither exit condition is met, return no change. The ^VIX weight must be 0 at all times. If the VIX is missing on a date, do nothing. A single decision day with VIX above 30 triggers the entry only when flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix30-dip-buy-spy-klimsa-2026 --match yes` (or `--match no --note "..."`)
