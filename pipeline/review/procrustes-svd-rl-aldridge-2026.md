# Procrustes-SVD Online Reinforcement Learner on SPY (`procrustes-svd-rl-aldridge-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Building AI Agents for Nonstationary Environments in Finance and Beyond (Irene Aldridge, 2026). https://arxiv.org/abs/2612.30728
- Found by: arxiv (`arxiv:2612.30728`); text used: full text (https://arxiv.org/html/2612.30728), read in memory, references and proofs removed (4,996 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a daily online learner that sets the SPY position, and it needs only SPY's daily high, low and close. It is graded low because exploration, the random draws and the exact form of the update are not stated for the market test, and the learner's path depends on them.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.39, annual return: None, annual vol: None
- Where: Table 6, Procrustes-SVD + Drift on daily SPY, 29 March 2018 to 27 November 2026, 2 bp trading cost. The table gives cumulative return +21.7% (not annualised) and maximum drawdown -13.7%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7.1)
- Rule 2: found in the paper (Section 7.2, Trend); our own choice: smoothing factor, recursive form and starting point of the average
- Rule 3: found in the paper (Section 7.2, Volatility)
- Rule 4: found in the paper (Section 7.2)
- Rule 5: found in the paper (Section 7.2, Evaluation protocol); our own choice: zero initial weights
- Rule 6: found in the paper (Section 5.1); our own choice: use of fewer than 120 transitions at the start
- Rule 7: found in the paper (Section 5.1); our own choice: Euclidean form of the projection
- Rule 8: found in the paper (Section 5.2); our own choice: identity rotation on the first day
- Rule 9: found in the paper (Section 5.3)
- Rule 10: found in the paper (Section 2); our own choice: epsilon of 0.10 in the market test, the seed and the tie-break
- Rule 11: found in the paper (Section 7.2, equation 12); our own choice: zero weight before the first decision
- Rule 12: found in the paper (Section 5.3); our own choice: normalisation by the squared feature norm

## Notes from extraction to coding
Row index of the 16x4 matrix is 4*state + action (action 0=Flat, 1=Half, 2=Full, 3=Short); columns are next states 0..3. Feature order: one-hot (4), L[4s:4s+4] flattened row by row (16), (U~ * [sigma1, sigma2])[4s:4s+4] flattened (8), global residual, local residual. Use the unrotated diagonal Sigma with the rotated U~, as the paper writes it.

Random draws: use np.random.RandomState(0). On every learning day, counted from 29 March 2018, draw u = random_sample() and k = randint(4), both always, and take action k if u < 0.10.

Order on day t: compute the state; append the transition; build P, the SVD, the alignment and the features; update yesterday's action weights using today's features for the max term; then choose today's action with the updated weights. Store yesterday's features as they were computed yesterday; do not recompute them. On the first day there is no transition and no update, and P is all 0.25, so the second singular value is about zero; let numpy's SVD handle it.

The strategy needs all history from 29 March 2018 and at least 61 earlier sessions for the volatility median. Replaying from the start on every call is quadratic, so cache the learner state by last processed date. The cached result must equal a fresh replay, and the cache must be discarded if the history passed in is shorter or differs. Return the target weight every day. The 0.0002 in the reward is part of the learning signal, not a backtest cost.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review procrustes-svd-rl-aldridge-2026 --match yes` (or `--match no --note "..."`)
