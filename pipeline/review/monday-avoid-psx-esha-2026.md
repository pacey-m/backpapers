# Monday-Avoidance Calendar Rule (Pakistan Stock Exchange evidence, EM ETF proxy) (`monday-avoid-psx-esha-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: ISLAMIC VERSUS CONVENTIONAL EQUITY INDEX DYNAMICS ON THE PA-KISTAN STOCK EXCHANGE: VOLATILITY REGIMES, ASYMMETRY, AND CALENDAR EFFECTS, 2012–2024 (Esha, Nizar Ul Haq*, 2026). https://doi.org/10.68156/h5a9wt15
- Found by: openalex (`doi:10.68156/h5a9wt15`); text used: open-access PDF (https://iijhmss.com/IIJHMSS/index.php/IIJHMSS/article/download/463/484), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper is mostly a descriptive risk comparison of two Pakistani indices, but it reports one tradable regularity: a strong Monday effect in both indices. Pakistani indices cannot be traded with the available data, so we test a Monday-avoidance rule on an emerging-market ETF as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports only buy-and-hold index Sharpe ratios (KSE-100 0.890, KMI-30 0.740, Table 1) and day-of-week regression coefficients (Table 5, Panel B). It gives no performance figure for a Monday-avoidance strategy.

## Notes from extraction to coding
Use the decision date's weekday (pandas dayofweek == 3 means Thursday) to set the weight to 0; otherwise the weight is 1.0. If Thursday is a holiday (no session), no exit is triggered that week and the position is held through the weekend; this is acceptable and documented. On the first decision date, apply the same rule (weight 1.0 unless it is a Thursday). Returning the same target as the current position causes no trade.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-avoid-psx-esha-2026 --match yes` (or `--match no --note "..."`)
