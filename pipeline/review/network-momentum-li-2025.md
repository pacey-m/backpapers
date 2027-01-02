# Network Momentum Trend Following with Lead-Lag Graphs (`network-momentum-li-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Follow the Leader: Enhancing Systematic Trend-Following Using Network Momentum (Linze Li, William Ferreira, 2025). https://arxiv.org/abs/2501.07135
- Found by: arxiv (`arxiv:2501.07135`); text used: full text (https://arxiv.org/html/2501.07135), read in memory, references and proofs removed (9,199 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms a daily long-short futures trend portfolio and reports its results, and the signal can be computed from daily futures prices. No network model is named as the main one (NMM-DDTW-E stands out only by its bootstrapped result), so the first one defined in full, classical DTW with a 132-day window, is used.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.243, annual return: 0.026, annual vol: 0.106
- Where: Table 1, Panel B (real price data, 2005 to 2024), row NMM-DTW: net Sharpe, net return and volatility. The bootstrapped average for the same model (Panel A) has a net Sharpe of 0.315.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1 and Appendix 7.1); our own choice: 19 of the 28 markets, those available to the engine
- Rule 2: found in the paper (Section 4.2, before Definition 4.2); our own choice: Returns instead of price differences; 22-value warm-up
- Rule 3: found in the paper (Section 4.2, after Definition 4.4); our own choice: Slow-to-fast ratio of 3 and the theoretical standard deviation scaling
- Rule 4: found in the paper (Section 5, model list item 2); our own choice: Standardising within the window, absolute-difference cost and no window limit
- Rule 5: found in the paper (Section 2.2, last paragraph); our own choice: Tie-breaking among modes
- Rule 6: found in the paper (Section 3)
- Rule 7: found in the paper (Section 3, equation (6) and Definition 4.5)
- Rule 8: found in the paper (Section 5, Definition 5.1); our own choice: Value of the normalisation constant c
- Rule 9: found in the paper (Section 5, after Definition 5.2); our own choice: Gross exposure cap of 2
- Rule 10: found in the paper (Section 4.3, grid search over alpha and beta); our own choice: In-sample window ending 2017, flat 3 bp ranking cost, tie-breaking, single selection
- Rule 11: found in the paper (Section 5, pnl calculation); our own choice: Start at the end of 2017, after the search window

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules use single-window classical DTW (NMM-DTW). The authors' headline model, best on their primary bootstrapped test, is NMM-DDTW-E. Apply DTW to equation (5) derivatives, over lookbacks 22, 44, 66, 88, 110 and 132; learn one graph per window, average the adjacency matrices, then normalise. (the paper: "assessment of the models is primarily based on their performance on the bootstrapped data")
- Rules fix alpha = beta = 1. The paper selects them by grid search over {0.001, 0.01, 0.1, 1, 10, 100} for each, taking the best in-sample net Sharpe. The rules should run this search on an initial or past-only window, with the backtest starting afterwards. (the paper: "on in-sample data to determine their optimal combination for achieving the highest net Sharpe")

## Notes from extraction to coding
History: ask for all history so far (expanding window), because the alpha/beta search needs everything up to the end of 2017 on every call. Run the search once, using only rows dated up to the last session of 2017, and cache the result so it is identical whichever date is called first. Return zero weights before the last session of 2017. Also return zero weights until at least 132 valid values of d exist after the 22-value warm-up. Compute EWMAs over all history available to the function. A market with sigma equal to 0 or missing data gets weight 0 and is left out of the graph for that day; N stays 19 in the weight formula.

Search shortcut: the solution satisfies A(alpha, beta) = sqrt(alpha/beta) * A'(alpha*beta), and the degree normalisation removes the scale factor. So the 36 pairs give only 11 distinct strategies, one per value of alpha*beta (10^-6 to 10^4). Solve each with alpha = 1 and beta = that product. Compute V and the oscillators once per date and reuse them for all 11. When reporting or breaking ties, only the product matters.

DTW speed: 171 pairs x 132 x 132 cells per day. Vectorise over pairs and fill the cost matrix one anti-diagonal at a time. Backtrack all pairs together, preferring the diagonal step, then the step back in X, then the step back in Y when predecessor costs tie. Only the latest 132-day window is needed per decision. Cache V by date.

Graph solver: with Z[i,j] = squared Euclidean distance between rows i and j of V, the problem over pairs i<j is to minimise sum w*Z - alpha*sum_i log(d_i) + 2*beta*sum w^2, with w >= 0. Solve the smooth concave dual over u > 0 (one value per node): maximise alpha*sum log(u_i) - sum_{i<j} max(0, u_i+u_j-Z_ij)^2/(8*beta), then set w_ij = max(0, u_i+u_j-Z_ij)/(4*beta) and d_i = alpha/u_i at the optimum. Use damped Newton with a backtracking line search that keeps u > 0. Add a very small ridge to the Hessian, and stop on a relative gradient tolerance with a fixed iteration cap. Start from u = max(Z)/2 + 1 or a similar deterministic point. Do not use plain coordinate ascent, which converges very slowly when Z is large. Small alpha*beta makes the problem stiff, so check convergence there.

Z is often in the hundreds or thousands, so the raw weights are tiny. This is expected, and the degree normalisation removes the scale, so do not threshold weights with an absolute cutoff. Compute D^(-1/2) from the actual row sums of the solved A.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review network-momentum-li-2025 --match yes` (or `--match no --note "..."`)
