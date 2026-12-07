# Indonesian End-of-Month Premium (Last Two Trading Days) (`eom-indonesia-roup-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: The Turn of the Month Is at the End of the Month in Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and Decay, 2000–2026 (Abdul Roup, 2026). https://doi.org/10.5281/zenodo.24680410
- Found by: openalex (`doi:10.5281/zenodo.24680410`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's core signal is a calendar rule: hold Indonesian equities over the last two trading days of each month. It needs only daily prices and a calendar, and it can be tested with the US-listed MSCI Indonesia ETF (EIDO). Only the abstract is available, so the execution details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute r with pandas only. Take the remaining dates in the month with pd.date_range(t + 1 day, month_end(t), freq='B') and use its length as r. No holiday calendar is used. Target {EIDO: 1.0} when r in (2, 3), else {EIDO: 0.0}. Return the target on every session, including the first decision. No lookback is needed, so only require that EIDO has a price on date t. If EIDO has no price yet, return 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review eom-indonesia-roup-2026 --match yes` (or `--match no --note "..."`)
