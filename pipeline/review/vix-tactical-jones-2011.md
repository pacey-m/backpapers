# Tactical Trend Following in VIX Futures (`vix-tactical-jones-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A Look at the Use of VIX Futures in Investment Portfolios: Buy-and-Hold versus Tactical Allocations (Travis L. Jones, 2011). https://doi.org/10.3905/jot.2011.6.2.022
- Found by: openalex (`doi:10.3905/jot.2011.6.2.022`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The tactical rule described in the abstract (hold VIX futures exposure when its trend favours it) can be tested with daily prices of a short-term VIX futures ETF. Only the abstract is available, so the trend measure and sizing are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the current holding of VIXY (position known to the strategy) to decide whether the state changed: return 'no change' if the signal is on and VIXY is already held, or if it is off and nothing is held. On the first decision, enter if the signal is on. If fewer than 20 closes are available, stay in cash. VIXY has had several reverse splits, so use adjusted closes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-tactical-jones-2011 --match yes` (or `--match no --note "..."`)
