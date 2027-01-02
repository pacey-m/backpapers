# Bitcoin-to-Tech-Sector Cross-Quantilogram Signal (`btc-to-tech-signal-bouri-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Tech titans and crypto giants: Mutual returns predictability and trading strategy implications (Elie I. Bouri, Amin Sokhanvar, Harald Kinateder, Serhan Çiftçioğlu, 2025). https://doi.org/10.1016/j.intfin.2024.102109
- Found by: openalex (`doi:10.1016/j.intfin.2024.102109#bitcoin-signal-trading-us-tech-stocks`); text used: full text (https://opus4.kobv.de/opus4-uni-passau/files/1925/bouri_etal_tech_titans_crypto_giants.pdf), read in memory, references and proofs removed (9,373 characters)
- One of several strategies in this paper: Bitcoin signal trading US tech stocks: The reverse direction of the paper's rule: Bitcoin (via GBTC, signal only) is the predictor, and the S&P 500 Information Technology sector (XLK) is traded long or short daily with the same significance, quantile-state, exit, 2% stop and 5% target rules.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state and test this reverse direction (Bitcoin signals trading the S&P 500 Information Technology sector). It can be built with XLK and GBTC daily closes, but the one-day fill delay and several undefined details make it a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.4, trading strategy); our own choice: GBTC as the Bitcoin signal and XLK as the sector instrument.
- Rule 2: found in the paper (Section 4.2, dynamic analysis); our own choice: 252 sessions for one year; 10% and 90% cut-offs for the states.
- Rule 3: found in the paper (Section 4.1.2); our own choice: Lag 1 only and the two quantile pairs used for trading.
- Rule 4: found in the paper (Fig. 7 caption); our own choice: Mean block length of 10, fixed seed and one-sided reading of the upper bound for positive dependence.
- Rule 5: found in the paper (Section 4.4, transaction costs bullet); our own choice: Definition of the expected return as a rolling conditional mean.
- Rule 6: found in the paper (Section 4.4, buy signal); our own choice: Roles of Bitcoin and stocks are swapped from the paper's example.
- Rule 7: found in the paper (Section 4.4, sell signal); our own choice: Roles of Bitcoin and stocks are swapped from the paper's example.
- Rule 8: found in the paper (Section 4.4, exit condition of the sell signal (mirrored for the buy signal)); our own choice: Bitcoin takes the role of stocks as predictor, checking continues on every later day, and an opposite signal reverses the position.
- Rule 9: found in the paper (Section 4.4, stop-loss and take-profit bullets); our own choice: Checked on daily closes only.
- Rule 10: found in the paper (Section 4.4, asset allocation); our own choice: Cash when flat and no resizing while a position is held.

## Notes from extraction to coding
Returns are simple daily returns on NYSE sessions. The first decision needs 253 returns (252 pairs plus the lag); before that, stay in cash.

State today: compare today's return with the 10% and 90% quantiles (numpy linear interpolation) of the latest 252 returns of that series, today included.

Cross-quantilogram: x = XLK returns s = t-251..t, z = GBTC returns s-1. q_x and q_z are sample quantiles of these 252 values. Hits are psi = (value < q) - level.

Bootstrap: draw indices with the stationary bootstrap (new random start with probability 0.1, otherwise the next index, wrapping around). Resample the (x, z) pairs jointly and recompute the quantiles in every replicate. Use np.random.default_rng with a fixed seed created inside each call so results are deterministic. A replicate with a zero denominator counts as statistic 0. Only run the bootstrap when the state and cost-filter conditions already allow an entry.

Cost filter: if no pair in the window qualifies, there is no trade.

Daily order: (1) if a position is held, test stop, target and predictor exit; (2) evaluate entry signals. An opposite signal reverses the position. A same-direction signal with no exit triggered means no change. If an exit is triggered and there is no opposite signal, set weight 0.

The predictor exit applies only to decision dates after the signal date. Apply stop and target only once an entry price exists. GBTC's weight is always 0. A GBTC return of exactly zero triggers neither entry nor exit.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-to-tech-signal-bouri-2025 --match yes` (or `--match no --note "..."`)
