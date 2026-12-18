# Pre-Christian-Holiday Drift in Indian Equities (INDA) (`christian-holiday-india-sing-2025`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Religious Holiday Anomaly : Evidence from the Indian Equity Market (Nang Biak Sing, Lal Ropuii, Rajkumar Giridhari Singh, 2025). https://doi.org/10.17010/ijf/2025/v19i3/174848
- Found by: openalex (`doi:10.17010/ijf/2025/v19i3/174848`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes pre- and post-holiday return effects for Indian religious holidays, with Christian holidays showing significant pre-holiday gains. Christian holidays (Good Friday, Christmas) have computable dates, so the effect can be tested on a US-listed India ETF with daily closes. The lunar-calendar holidays are left out.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hardcode no dates: compute Easter with the anonymous Gregorian algorithm. Good Friday and 25 December are NYSE holidays, so P is simply the last session before the holiday date. INDA has traded since 2012, so history is fine. Return weight 0 (not 'no change') on non-signal days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review christian-holiday-india-sing-2025 --match yes` (or `--match no --note "..."`)
