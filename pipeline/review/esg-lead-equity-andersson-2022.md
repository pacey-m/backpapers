# ESG Fund Returns as a Weekly Lead Signal for Conventional Equities (`esg-lead-equity-andersson-2022`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: ESG investment: What do we learn from its interaction with stock, currency and commodity markets? (Emil Andersson, Mahim Hoque, Md. Lutfur Rahman, Gazi Salah Uddin, Ranadeva Jayasekera, 2022). https://doi.org/10.1002/ijfe.2341
- Found by: openalex (`doi:10.1002/ijfe.2341#esg-lead-signal-for-conventional-equities`); text used: abstract only (no open full text)
- One of several strategies in this paper: ESG lead signal for conventional equities: Weekly long or short in conventional equity ETFs (SPY, EFA, EEM) according to the rolling-regression forecast from last week's ESG fund (SUSA) return, controlling for each ETF's own lagged return. It follows the paper's causality from ESG to conventional equity returns.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The lead-lag link from ESG to conventional equity returns can be tested with daily prices of an ESG ETF and conventional equity ETFs. The weekly long-short forecasting rule has its own signal and is the variant assigned to this entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build weekly closes with resample('W-FRI').last() on the daily history and drop empty weeks; the decision date is the last session of its week, so the final bin is complete (holiday Fridays included). Align the four series on common weeks and drop missing values before computing returns. The regression pairs are (y_t; 1, y_{t-1}, susa_{t-1}) for the latest 104 values of t, which needs 106 weekly closes. Use numpy.linalg.lstsq. The forecast uses [1, y_T, susa_T], where T is the week ending on the decision date. Always return weight 0 for SUSA.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review esg-lead-equity-andersson-2022 --match yes` (or `--match no --note "..."`)
