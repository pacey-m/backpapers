# Procrustes-SVD Online Reinforcement Learner on Bitcoin (`procrustes-svd-btc-aldridge-2026`)

- Outcome: **failed** on 2027-01-01 (AI-generated, unverified)
- Paper: Building AI Agents for Nonstationary Environments in Finance and Beyond (Irene Aldridge, 2026). https://arxiv.org/abs/2612.30728
- Found by: arxiv (`arxiv:2612.30728#procrustes-svd-online-learner-on-bitcoin`); text used: full text (https://arxiv.org/html/2612.30728), read in memory, references and proofs removed (4,996 characters)
- One of several strategies in this paper: Procrustes-SVD online learner on Bitcoin: The same proposed learner (trend and Parkinson-volatility states, four positions, aligned rank-2 transition features) applied daily to BTC-USD, which the paper reports from 2022 to November 2026.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Section 7.5 states that the same learners, including the proposed Procrustes-SVD one, were run on daily BTC-USD and reports the result. The state, actions, features and step size are defined, and daily high, low and close for BTC are available; the unstated learner details are filled with standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7.5); our own choice: Fill time one minute after the 24:00 UTC close.
- Rule 2: found in the paper (Section 7.2, item 1); our own choice: Recursive EMA with span 20.
- Rule 3: found in the paper (Section 7.2, item 2)
- Rule 4: found in the paper (Section 7.2)
- Rule 5: found in the paper (Section 7.2, equation 12)
- Rule 6: found in the paper (Section 5.1); our own choice: Using all transitions while fewer than 120 exist.
- Rule 7: found in the paper (Section 5.1); our own choice: Euclidean projection.
- Rule 8: found in the paper (Section 5.2); our own choice: Reference basis on the first day.
- Rule 9: found in the paper (Section 5.3)
- Rule 10: found in the paper (Section 5.3); our own choice: Normalisation formula, constant step size and zero initial weights.
- Rule 11: found in the paper (Section 7.2, Evaluation protocol); our own choice: No exploration, tie order and daily replay over the available window.

## Notes from extraction to coding
Use intraday mode with one bar per day and the decision time "close". Replay order for each day t in the window, once 60 earlier Parkinson values exist: (1) compute s_t; (2) if there was a previous step, append (s_{t-1}, a_{t-1}, s_t) to the transition buffer and keep the last 120; (3) build P, the SVD, the alignment and the features for day t (keep P_lr, U R Sigma and the residual so phi_t(s) can be formed for any s); (4) if there was a previous step, compute r_t with the previous action and the one before it (position 0 before the first), then update using the stored phi_{t-1}(s_{t-1}) and max_a w_a . phi_t(s_t) with the pre-update weights; (5) choose a_t greedily with the updated weights. The row index of (s, a) is 4*s + a. Use np.linalg.svd. With an empty buffer the matrix is uniform; no special handling is needed. Return the weight for today's action every day.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 700 1Day bars needs 669 more bars before 2017-12-02 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review procrustes-svd-btc-aldridge-2026 --match yes` (or `--match no --note "..."`)
