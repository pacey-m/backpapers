# Network Momentum across Futures Markets (`network-momentum-pu-2023`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Network Momentum across Asset Classes (Xingyue Pu, Stephen Roberts, Xiaowen Dong, Stefan Zohren, 2023). https://arxiv.org/abs/2308.11294
- Found by: arxiv (`arxiv:2308.11294`); text used: full text (https://arxiv.org/html/2308.11294), read in memory, references and proofs removed (6,973 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a complete daily long/short strategy on continuous futures that uses only price data. The graph learning step is a small convex problem that numpy can solve, and 37 of its markets are available as futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.363, annual return: 0.07, annual vol: 0.052
- Where: Table 1, Panel A (raw signals, without portfolio-level volatility rescaling), GMOM, 2000-2022, before transaction costs, 64 futures.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1); our own choice: Our 37-market subset of the paper's universe.
- Rule 2: found in the paper (Section 2.2)
- Rule 3: found in the paper (Section 2.2)
- Rule 4: found in the paper (Section 2.2)
- Rule 5: found in the paper (Section 3.1, Eq. (4))
- Rule 6: found in the paper (Section 3.1, Eq. (5)); our own choice: Zeros for markets absent from a window; requiring all five windows.
- Rule 7: found in the paper (Section 3.1, Eq. (6))
- Rule 8: found in the paper (Section 3.2, Eq. (7))
- Rule 9: found in the paper (Section 3.2, Eq. (8))
- Rule 10: found in the paper (Section 4.1, Optimisation Details); our own choice: Calendar dates of the fits, set by our data starting in 2012.
- Rule 11: found in the paper (Section 4.1, Optimisation Details); our own choice: Mean squared error as the selection criterion and the refit on all training days.
- Rule 12: found in the paper (Section 3.2, Eq. (9)); our own choice: Annualisation with 252 sessions.
- Rule 13: our own choice: Gross exposure cap of 2 and omission of the portfolio-level rescaling.

## Notes from extraction to coding
Solving the graph: let z_ij = sum over the window of the squared distance between the 8-feature vectors of i and j. The objective is sum_{i<j} z_ij w_ij - alpha*sum_i log d_i + 2*beta*sum_{i<j} w_ij^2, with w >= 0.

Dual form: w_ij = max(0, lam_i + lam_j - z_ij) / (4*beta), where lam > 0 maximises alpha*sum log lam_i - sum_{i<j} max(0, lam_i + lam_j - z_ij)^2 / (8*beta). At the optimum d_i = alpha / lam_i. This is a concave problem in only N variables. Solve it with damped Newton steps, keep lam positive, warm-start from the previous day and use a fixed tolerance and iteration cap.

Scaling shortcut: A(z, alpha, beta) = sqrt(alpha/beta) * A(z/sqrt(alpha*beta), 1, 1). The common factor cancels in the final normalisation, so only the product alpha*beta matters. Search just the distinct products of the grid. Round the products before removing duplicates and take the smallest product on ties.

Build z quickly from cumulative sums of the daily pairwise squared distances.

To keep the grid search affordable, it may use every 5th training session, both for fitting and validation. The final regression and all trading-day signals use each day's own graph.

Usable days: all five windows need 1260 sessions of features, and features need about 315 sessions of prices. The first usable training day therefore falls around mid-2018. A market enters a window only when its features are complete over that window. RTY=F and other later-starting series join when ready. A market with no edges in the averaged matrix gets no forecast and is not counted in N.

sign(0) = 0. Prices are back-adjusted, so use returns for the return features. The MACD features are ratios, and so scale-free. Cache the fitted parameters and graphs, deterministically, per decision date. The first decision with positions is the first session whose latest fit (end of 2021) is available, that is, the last session of 2021.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review network-momentum-pu-2023 --match yes` (or `--match no --note "..."`)
