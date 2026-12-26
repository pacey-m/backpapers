# Forecasting Currencies from Stock Return Differentials (Uncovered Equity Parity) (`uep-fx-salisu-2021`)

- Outcome: **failed** on 2026-12-26 (AI-generated, unverified)
- Paper: Stock markets and exchange rate behavior of the BRICS (Afees Adebare Salisu, Juncal Cuñado, Kazeem O. Isah, Rangan Gupta, 2021). https://doi.org/10.1002/for.2795
- Found by: openalex (`doi:10.1002/for.2795`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal (a domestic-minus-US stock return differential, with oil as a global control, forecasting the exchange rate) needs only daily prices. BRICS currencies are not available, so it is tested on developed-market currency ETFs as a loose proxy, working from the abstract only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample to weekly using the last available session of each calendar week (for example by W-FRI period), including the decision date as week t. Forward-fill the daily series before resampling so that foreign holidays do not create gaps. Use numpy.linalg.lstsq with an intercept. Drop pairs containing NaN and take the last 104 valid ones. If x1(t) or x2(t) is NaN, the weight is 0. 106 weeks is about 530 sessions, within the history limit.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: ^N225: missing prices on 1 sessions, first 2019-05-06

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review uep-fx-salisu-2021 --match yes` (or `--match no --note "..."`)
