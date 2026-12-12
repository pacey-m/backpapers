# Anticipated Jump Risk Shift Timing (VIX9D Proxy) (`ajr-shift-timing-hizmeri-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: The Anticipated Jump Risk Premium (Rodrigo Hizmeri, Alexandros Kostakis, Lucio Sarno, 2026). https://doi.org/10.2139/ssrn.7774939
- Found by: ssrn (`doi:10.2139/ssrn.7774939`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core idea is to be long the S&P 500 only after unusually large daily shifts in short-dated option-implied risk. The 1-day option jump measure is not available, but daily changes in the 9-day VIX (^VIX9D, a Yahoo index used only as a signal) give a loose, testable proxy, so we replicate with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align ^VIX9D to SPY sessions by forward-filling at most one missing day. If ^VIX9D has a missing value on t or t-1, return weight 0. Until 252 valid shift observations are available, return weight 0 (warm-up). Use numpy percentile with linear interpolation on the window of the last 252 x values, including x_t. Fall back to ^VIX only if ^VIX9D history is unavailable in Yahoo, and flag it if so.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ajr-shift-timing-hizmeri-2026 --match yes` (or `--match no --note "..."`)
