# AR(1) Forecast Sign Rule on NVDA and JPM (`ar1-sign-rule-mandal-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Does News Sentiment Add to Return Forecasts? A Leakage-Controlled Walk-Forward Evaluation with Market-Aligned Labels (Sohom Mandal, 2026). https://arxiv.org/abs/2611.40394
- Found by: arxiv (`arxiv:2611.40394#ar-1-next-day-forecast-sign-rule`); text used: full text (https://arxiv.org/html/2611.40394), read in memory, references and proofs removed (2,219 characters)
- One of several strategies in this paper: AR(1) next-day forecast sign rule: Each day, go long or short NVDA and JPM by the sign of an AR(1) forecast of the next-day return, with parameters estimated on each walk-forward training window. It relies only on the stock's latest daily return and trades far more often than the ridge rule.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests this rule: an AR(1) next-day return forecast fitted on training data, traded long or short by its sign on NVDA and JPM (Sections 4.4 and 4.5, Table 6). It needs only daily prices and the price one minute before the close.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 6 reports the AR(1) rule only per stock (NVDA Sharpe 3.01, annual return 354.8%; JPM Sharpe -2.11, annual return -69.7%; net of 5 bp one-way cost, July 2019 to June 2020). There is no figure for the two-stock portfolio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Timing (Prices)); our own choice: Equal 50% split between the two stocks; the paper tests each separately.
- Rule 2: found in the paper (Section 4.1, Targets and Features)
- Rule 3: found in the paper (Section 4.5, Evaluation); our own choice: Half-year re-estimation outside the paper's two test windows, and the December 2016 start for early JPM estimations.
- Rule 4: found in the paper (Section 4.4, Models)
- Rule 5: found in the paper (Section 4.4, Models); our own choice: Least squares with an intercept.
- Rule 6: found in the paper (Section 4.5, Evaluation (trading test)); our own choice: Decision one minute before the close, position size of 50% per stock, and flat on a zero forecast.

## Notes from extraction to coding
Decision time is "close-1" on every NYSE session, and the backtest starts in 2018. The estimation cutoff for a decision date d is the last session of the latest June or December that ended before d's half-year. On the last session of June or December itself, still use the previous cutoff. The first cutoff needed is the last session of December 2017. Build training returns from daily adjusted closes. The first return in a window is that of its first session, measured against the prior close. Purge: list the sessions t from the window start to the cutoff C, remove the last three, and pair r_t with r_{t+1}, so the latest target is the return two sessions before C. Today's return at close-1 must be on the same split and dividend basis as the previous close (NVDA split in July 2021 and June 2024). If a stock's price at decision time is missing, keep its previous position. Set both target weights at each decision.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ar1-sign-rule-mandal-2026 --match yes` (or `--match no --note "..."`)
