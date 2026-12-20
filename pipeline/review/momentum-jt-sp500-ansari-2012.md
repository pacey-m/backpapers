# Jegadeesh-Titman Momentum (India paper) on S&P 500 stocks (`momentum-jt-sp500-ansari-2012`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Momentum anomaly: evidence from India (Valeed Ahmad Ansari, Soha Khan, 2012). https://doi.org/10.1108/03074351211193730
- Found by: openalex (`doi:10.1108/03074351211193730`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper applies Jegadeesh-Titman price momentum, which can be computed from daily closes. Indian stocks are not available, so I test the same long-short rule on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end dates in the available history. For cohort i (i=0..5), compute signals using only data up to the month-end i months earlier, restricted to stocks with valid prices at both required offsets. Use decile size max(1, floor(n/10)). If fewer than 6 cohorts are available, average over the ones available but divide by 6 only once all exist. Skip if there are fewer than 50 stocks with a valid signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-jt-sp500-ansari-2012 --match yes` (or `--match no --note "..."`)
