# Opening Range Width Regime Model (QQQ proxy) (`opening-range-regime-qqq-albanez-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The Opening Range Regime Model (Manolo Albañez, 2026). https://doi.org/10.2139/ssrn.7799218
- Found by: ssrn (`doi:10.2139/ssrn.7799218`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes an opening-range-width regime model with a fixed rule per regime, but the nine rules are not disclosed. A QQQ intraday proxy with our own assumed regime rules can be tested.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Open at 9:30 is the first bar's open; the 10:00 decision uses the first 30-minute bar (9:30-10:00). Keep a rolling list of past widths, computed from prior sessions only. Percentile rank = fraction of past 250 widths below today's width. Bucket = min(8, floor(rank*9)) + 1. Skip sessions with missing bars or a half-day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review opening-range-regime-qqq-albanez-2026 --match yes` (or `--match no --note "..."`)
