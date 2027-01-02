# Low-Rank Online Reinforcement Learner on Bitcoin (`svd-rl-bitcoin-aldridge-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Building AI Agents for Nonstationary Environments in Finance and Beyond (Irene Aldridge, 2026). https://arxiv.org/abs/2612.30728
- Found by: arxiv (`arxiv:2612.30728#procrustes-svd-learner-on-bitcoin`); text used: full text (https://arxiv.org/html/2612.30728), read in memory, references and proofs removed (4,996 characters)
- One of several strategies in this paper: Procrustes-SVD learner on Bitcoin: The same proposed online learner (trend and range-volatility states, aligned rank-2 transition features plus residual sizes, four positions from -50% to +100%) run daily on BTC-USD from 2022, as in Section 7.5 and Figure 2.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Section 7.5 applies the proposed learner to daily BTC-USD from 2022 and reports what it earned, and the signal needs only daily high, low and close. Deciding at 23:59 UTC on 1-minute Bitcoin data lets each position earn the close-to-close return the paper assigns to it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7.2); our own choice: Making the first decision on 1 January 2022, and deciding one minute before the close so that the order fills at the close.
- Rule 2: found in the paper (Section 7.2, item 1 (Trend)); our own choice: The recursion and smoothing constant of the exponential average.
- Rule 3: found in the paper (Section 7.2, item 2 (Volatility))
- Rule 4: found in the paper (Section 7.2)
- Rule 5: found in the paper (Section 7.2, eq. (12)); our own choice: The weight before the first action is taken as zero.
- Rule 6: found in the paper (Section 5.1); our own choice: Using fewer than 120 transitions at the start.
- Rule 7: found in the paper (Section 5.1); our own choice: Euclidean projection.
- Rule 8: found in the paper (Section 5.2); our own choice: Identity rotation on the first day.
- Rule 9: found in the paper (Section 5.3, Procrustes-SVD + Drift)
- Rule 10: found in the paper (Section 5.3); our own choice: Zero initial weights, the exact normalisation of the update, and which day's features enter the target.
- Rule 11: found in the paper (Section 2); our own choice: Epsilon of 0.10 for the market run, tie-breaking and the date-based seed.
- Rule 12: found in the paper (Section 7.5 (period) and Section 7.2, Evaluation protocol (online, no training period)); our own choice: Warming up the two indicators on pre-2022 prices and starting on 1 January.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules start the learner in 2015, effectively pre-training it for seven years. The paper's Bitcoin run begins in 2022, online with no training period. Initialise weights, transition window and alignment basis at the start of 2022 and trade from then; use earlier prices only to warm up the EMA and volatility median. About five years of backtest remain. (the paper: "Bitcoin quoted in US dollars (BTC-USD) from 2022 to November 27, 2026")

## Notes from extraction to coding
Intraday crypto strategy with one decision time, "close-1" (23:59 UTC); the order fills at 24:00 UTC. Do not use a decision at "close", which would fill at the next day's open.

Day t's bar at the decision is built from the minutes 00:00 up to 23:59 UTC. It must not include anything later. Each day's state, reward, features and action are fixed at its own decision. When replaying history, build past days the same way if the data interface allows it. If it only gives complete bars for past days, use those (the difference is one minute).

Start date: the backtest must begin on 2022-01-01. Do not score 2018-2021 as a stretch of cash. Declare the required history so that the first decision falls on that date, and check the date itself. The learner replay always begins on 2022-01-01. Days before it feed only the EMA and the volatility median (at least 60 earlier days; use all that are available for the EMA).

Daily loop order for day t: (1) compute s_t; (2) if a previous action exists, compute r_t and append the transition; (3) build P_hat, the SVD, the alignment and today's features for all needed states; (4) apply the TD update to w_{a_{t-1}}, computing max_a Q_t(s_t, a) before changing the weights; (5) choose a_t with the updated weights; (6) return the weight of a_t.

On 2022-01-01 there is no transition and no update. P_hat is then uniform (all 0.25). Its second singular value is zero, so the basis is numerically arbitrary, which is acceptable.

Use singular values in descending order with the unrotated diagonal matrix (not R' S R) for the 8 spectral features, as the paper writes it.

Initialise the EMA with the first available close. Skip days with missing or non-positive high or low, or carry the previous state forward.

Randomness: for example np.random.default_rng([2026, date.toordinal()]); draw u first, then the random action if u < 0.10.

The learner is path-dependent. You may cache its state by date to avoid replaying on every call, but the results must equal a full replay from 2022-01-01. The 2 bp term belongs only to the learning reward; the engine charges its own trading costs.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: BTC-USD has intraday prices only from 2017-12-01: with lookback 3683519 1Min bars the backtest would be only 2.1 years long (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review svd-rl-bitcoin-aldridge-2026 --match yes` (or `--match no --note "..."`)
