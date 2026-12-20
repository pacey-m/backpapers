# VIX-Spike Flight to Safety: Short EM Equities, Long Treasuries (`vix-spike-flight-to-safety-chhatwal-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Behavioral Dimensions of FPI: Do Global Risk Sentiments Influence Indian Inflows? (Hritika Chhatwal, 2026). https://journalskart.com/journals/dias-technology-review/article/view/1350
- Found by: openalex (`title:behavioral dimensions of fpi do global risk sentiments influence indian inflows#vix-spike-carry-unwind-fx`); text used: abstract only (no open full text)
- One of several strategies in this paper: VIX-spike carry-unwind FX: After a weekly z-score spike in ^VIX (52-week window, z>1), short AUD_JPY (a high-yield vs safe-haven pair) for the next week; otherwise stay flat. G10 currency pairs, weekly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's finding that VIX spikes trigger flight-to-safety outflows from emerging-market equities can be traded on a single NYSE calendar. The rule shorts EEM and goes long TLT after a VIX z-score spike, with ^VIX used only as a signal. This avoids the earlier mix of FX pairs and exchange-listed tickers.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample ^VIX daily closes to weekly (last session of each week) and use the last 52 weekly values (including the current one) for the mean and sample std (ddof=1). Return all-zero weights if fewer than 52 weekly values are available or if std is 0. Weights are set at each weekly decision and replaced at the next one. ^VIX weight must always be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-spike-flight-to-safety-chhatwal-2026 --match yes` (or `--match no --note "..."`)
