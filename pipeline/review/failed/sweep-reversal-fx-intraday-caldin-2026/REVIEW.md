# Liquidity Sweep Reversal on G10 FX (Intraday) (`sweep-reversal-fx-intraday-caldin-2026`)

- Outcome: **failed** on 2026-12-17 (AI-generated, unverified)
- Paper: LAB #5488 NEUTRAL: TG AUTO: CHAMPION PIPELINE v2 #5487: FAILS_BENCH — TG AUTO: BASE 44 ORDER: Analyse Video Insights fo — E8 Intelligence Research (Andrew Stewart Caldin, 2026). https://doi.org/10.5281/zenodo.24361122
- Found by: openalex (`doi:10.5281/zenodo.24361122`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract is only a failed lab log of a 'sweep_reversal' engine on intraday forex, with no rules given. A liquidity-sweep reversal can still be written as a testable intraday FX rule, so I implemented it from the abstract at low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Intraday FX data starts 2017-12-01, so the 2018 start is fine. Decision times are 09:00 and 16:00 NY, plus optional hourly checks for the stop; a decision-time order fills one minute later. The 17:00-02:00 window crosses midnight, so build it from the previous evening's bars. If the range bars are missing, stay flat. Only enter at 09:00; never re-enter later in the day.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sweep-reversal-fx-intraday-caldin-2026 --match yes` (or `--match no --note "..."`)
