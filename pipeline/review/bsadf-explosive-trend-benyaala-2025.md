# Explosive-Regime (Backward SADF) Trend on Multi-Asset ETFs (`bsadf-explosive-trend-benyaala-2025`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Detecting and analyzing explosive bubbles and their relationship with volatility: evidence from Tunisia (Sirine Ben Yaâla, Jamel Eddine Henchiri, 2025). https://doi.org/10.1108/rausp-05-2024-0097
- Found by: openalex (`doi:10.1108/rausp-05-2024-0097`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is an empirical bubble-detection study (SADF/GSADF and Markov-switching GARCH) on Tunisian stocks, but explosive-regime detection can be turned into a tradable rule on liquid ETFs from daily prices. It is implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement the ADF regression with OLS in numpy (dy on constant, y_lag, dy_lag1) and take the t-stat of the y_lag coefficient. If fewer than 250 sessions are available for an ETF, give it weight 0. Use the last 250 log closes. With a 5-session step for start indices, the longest window (start at the first index) must always be included. A weekly decision with no signal means all cash. Fixed slot weight is 1/12 per ETF.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bsadf-explosive-trend-benyaala-2025 --match yes` (or `--match no --note "..."`)
