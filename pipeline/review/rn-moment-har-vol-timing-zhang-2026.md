# HAR Variance Timing with Option-Implied Variance and Skew (SPY proxy) (`rn-moment-har-vol-timing-zhang-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: The Role of Risk‐Neutral Moments in Forecasting Future Realised Variance: An International Perspective (Junyu Zhang, Xinfeng Ruan, Jin E. Zhang, 2026). https://doi.org/10.1002/ijfe.70328
- Found by: openalex (`doi:10.1002/ijfe.70328`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/ijfe.70328)
- Model: claude-opus-5-5
- Decision: replicate. The paper's core signal is a forecast of future realised variance that adds option-implied (risk-neutral) moments to the HAR-RV model, then used in a variance-timing allocation. Option-implied variance and skewness for the US market are available as Yahoo index series (^VIX, ^SKEW), so a single-market, abstract-only proxy can be tested with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy least squares (np.linalg.lstsq) with an intercept column. Training rows: sessions t where t-21 has a return (i.e. 22 returns available), IV2 and RNS are non-NaN, and t+22 <= index of T, so that FRV uses only data up to and including T. Drop rows with any NaN. If the forecast is NaN, for example because VIX or SKEW is missing at T even after forward-filling, fall back to the previous weight, or to 1.0 if there is none. Return weights {'SPY': w, '^VIX': 0, '^SKEW': 0}.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rn-moment-har-vol-timing-zhang-2026 --match yes` (or `--match no --note "..."`)
