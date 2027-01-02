# Procrustes-SVD Online Reinforcement Learner on Bitcoin (`procrustes-qlearner-btc-aldridge-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Building AI Agents for Nonstationary Environments in Finance and Beyond (Irene Aldridge, 2026). https://arxiv.org/abs/2612.30728
- Found by: arxiv (`arxiv:2612.30728#procrustes-svd-online-learner-on-bitcoin`); text used: full text (https://arxiv.org/html/2612.30728), read in memory, references and proofs removed (4,996 characters)
- One of several strategies in this paper: Procrustes-SVD online learner on Bitcoin: The same proposed learner (trend and Parkinson-volatility states, four positions, aligned rank-2 transition features) applied daily to BTC-USD, which the paper reports from 2022 to November 2026.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states that it ran the same learner on daily BTC-USD from 2022, and every input can be built from free Bitcoin minute data. It is a different instrument and market from the SPY entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7.2); our own choice: Deciding at 23:59 UTC and building daily bars from minutes up to then.
- Rule 2: found in the paper (Section 7.2, item 1); our own choice: Recursive EMA with smoothing 2/21, started on 2021-01-01.
- Rule 3: found in the paper (Section 7.2, item 2)
- Rule 4: found in the paper (Section 7.2)
- Rule 5: found in the paper (Section 7.2, eq. 12); our own choice: Position before the first decision is zero.
- Rule 6: found in the paper (Section 5.1); our own choice: Fewer than 120 transitions are used at the start.
- Rule 7: found in the paper (Section 5.1, eqs. 10-11); our own choice: Euclidean projection.
- Rule 8: found in the paper (Section 5.2); our own choice: Previous aligned basis as reference; identity on the first day.
- Rule 9: found in the paper (Section 5.3)
- Rule 10: found in the paper (Section 5.3); our own choice: Zero initial weights, squared-norm normaliser and constant step size.
- Rule 11: found in the paper (Section 2); our own choice: Exploration rate of 0.10 for the market test (stated only for the simulation), tie-breaking order and random seed.
- Rule 12: found in the paper (Section 7.5); our own choice: First decision on 1 January 2022, indicator warm-up on earlier prices, and the online no-reset protocol carried over from the SPY application.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules start the empty learner on 2018-01-01 as "our choice". Section 7.5 says the Bitcoin run begins in 2022, and that is computable here. The learner should start empty in 2022, using earlier prices at most to warm up indicators. Its path, and so its positions, depend on the start date. (the paper: "Bitcoin quoted in US dollars (BTC-USD) from 2022 to November 27, 2026")

## Notes from extraction to coding
Intraday strategy with a single decision per UTC day at "close-1" (23:59); the order fills one minute later, at 24:00. Weekends are included.

Build each day's bar from 1-minute data from 00:00 up to what is visible at 23:59: High = max of highs, Low = min of lows, Close = last available close. Apply the same 23:59 cut-off to every past day, even though its last minute is visible later, so that a replay reproduces the earlier decisions exactly. Do not use the official full-day bar for past days.

The learner starts on 2022-01-01. The backtest should also begin there, so that years of cash do not enter the statistics. Request history from 2021-01-01 at least, and return zero weight before 2022-01-01.

The strategy is path dependent: on each call, replay from 2022-01-01 to the decision date, or cache the daily bars and learner state only if the result is identical to a full replay.

Randomness: build a generator from a fixed seed plus the date, for example np.random.default_rng([100, date.toordinal()]). Draw one uniform (explore if < 0.10), then one integer in 0..3.

Daily order: (1) compute s_t; (2) append the transition (s_{t-1}, a_{t-1}, s_t); (3) build P_hat, the SVD, the alignment and the features phi_t for all four states; (4) compute reward and delta, then update w_{a_{t-1}} using the stored phi_{t-1}(s_{t-1}); (5) choose a_t with the updated weights and phi_t(s_t); (6) store phi_t(s_t) and a_t.

First learner day: there is no transition yet, so P_hat is all 0.25 and no update is made. Still compute features and choose an action. Do not pre-fill the transition buffer or weights with pre-2022 data.

P_hat has rank 1 at the start and many identical uniform rows later, so the second singular vector can be arbitrary. Use np.linalg.svd(full_matrices=False). On the first day, flip each right singular vector (and its left partner) so that its largest-magnitude entry is positive.

Simplex projection: use the standard sort-based Euclidean projection, row by row.

Spectral features use U~ times the diagonal matrix of the unrotated singular values, as the paper writes it, not R^T Sigma R.

The volatility median needs 60 prior days. If High or Low is missing or non-positive on a day, treat b_vol as 0. If a day has no minute data at all, skip the day and return no change.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: BTC-USD has intraday prices only from 2017-12-01: with lookback 3677760 1Min bars the backtest would be only 2.1 years long (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review procrustes-qlearner-btc-aldridge-2026 --match yes` (or `--match no --note "..."`)
