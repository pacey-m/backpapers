# Sector-Specific Day-of-Week Seasonality Long-Short (`sector-weekday-seasonal-ls-quansouh-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Do Calendar Anomalies Matter? Examining their influence on Stock Returns and Market Efficiency (Nora AbdelRahman AbdelHameed Quansouh, Mohamed Elayashy Mohamed Ahmed, Mohamed Elayashy Mohamed Ahmed, 2026). https://doi.org/10.21608/jces.2026.546381
- Found by: openalex (`doi:10.21608/jces.2026.546381`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes sector-specific calendar (day-of-week, month) seasonality used to pick strategies per sector, which can be tested on US sector ETFs with a rolling weekday-seasonality long-short rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the second session after the decision date as the target weekday, since orders fill at the next close. Require at least about 30 observations per weekday per ETF, otherwise stay in cash. Use the sample standard deviation (ddof=1). Break ties by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sector-weekday-seasonal-ls-quansouh-2026 --match yes` (or `--match no --note "..."`)
