# Procrustes-SVD Online Reinforcement Learner on SPY (`procrustes-svd-learner-aldridge-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Building AI Agents for Nonstationary Environments in Finance and Beyond (Irene Aldridge, 2026). https://arxiv.org/abs/2612.30728
- Found by: arxiv (`arxiv:2612.30728`); text used: full text (https://arxiv.org/html/2612.30728), read in memory, references and proofs removed (4,996 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its proposed learner's states, positions, reward, features and main settings, and reports its daily results on SPY. The daily high, low and close it needs are available, and the few open details have standard fills that are listed as deviations.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.39, annual return: None, annual vol: None
- Where: Table 6, row Procrustes-SVD + Drift: daily SPY, March 29, 2018 to November 27, 2026, 2 bp trading cost (cumulative return 21.7%, maximum drawdown -13.7%).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7.1); our own choice: The decision one minute before the close.
- Rule 2: found in the paper (Section 7.2, item 1); our own choice: The smoothing factor 2/21.
- Rule 3: found in the paper (Section 7.2, item 2)
- Rule 4: found in the paper (Section 7.2)
- Rule 5: found in the paper (Section 5.1); our own choice: Using all transitions while fewer than 120 exist.
- Rule 6: found in the paper (Section 5.1); our own choice: Euclidean projection.
- Rule 7: found in the paper (Section 5.2); our own choice: Identity rotation on the first day.
- Rule 8: found in the paper (Section 5.3)
- Rule 9: found in the paper (Section 2); our own choice: Exploration rate 0.10 taken from the simulation, zero initial weights, tie order and random seed.
- Rule 10: found in the paper (Section 5.3); our own choice: The normalisation by 1 plus the squared feature norm and holding the step size constant.
- Rule 11: found in the paper (Section 7.2, Evaluation protocol); our own choice: Replaying the learning over the available history window.

## Notes from extraction to coding
Use one-per-day bars if the bar at 'close-1' includes the current session up to that minute; otherwise build the day's high, low and close from finer bars of the session. Do not include bars after the decision time for the current day. Past days use their full-session high, low and close.

Replay: on each call, start at the first session in the window that has a valid state (60 prior Parkinson values and an EMA started at the first close). Set zero weights, an empty transition buffer and no reference basis. The previous weight before the first action is 0. Loop forward to today and return today's action weight.

Draws: for each day use rng = np.random.default_rng([12345, yyyymmdd]); u = rng.random(); k = rng.integers(4). Explore with k if u < 0.10. This keeps each date's draw the same whatever the replay start.

While the buffer is empty, P_hat is uniform (0.25). The SVD of the 16 x 4 matrix gives Vt; A = Vt[:2].T and U2 = U[:, :2]. The row index is 4*s + a. The singular-value matrix in the features is diag(s1, s2), not the rotated one.

The day-t features stored for the update are those computed on day t. The next-state features are computed on day t+1, and the same vector is then used for the day t+1 choice after the weight update. Return the weight every session; unchanged targets need no special handling.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review procrustes-svd-learner-aldridge-2026 --match yes` (or `--match no --note "..."`)
