# Minimum-Variance Portfolio of Fundamentals-Clustered Sectors (`learned-sectors-weerawarana-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Learned Sectors: A fundamentals-driven sector reclassification project (Rukmal Weerawarana, Yiyi Zhu, Yuzhen He, 2019). https://arxiv.org/abs/1906.03935
- Found by: arxiv (`arxiv:1906.03935`); text used: full text (https://arxiv.org/html/1906.03935), read in memory, references and proofs removed (7,224 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and backtests a portfolio: sector baskets from hierarchical clustering of reported fundamentals, combined by long-only minimum variance and rebalanced monthly. S&P 500 accounts and prices cover all but one of its 15 inputs, which can be closely derived, but it never states the covariance lookback.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Fundamentals Data Overview); our own choice: Using point-in-time members and requiring total assets and 253 closes
- Rule 2: found in the paper (Section 4.2, Feature Selection and Table 4.1); our own choice: Derivation of non-operating income and gross profit, and setting missing figures to 0
- Rule 3: found in the paper (Section 6.1.1, Distance Metric)
- Rule 4: found in the paper (Abstract and Section 8.3, Risk-Adjusted Return Optimal Universe)
- Rule 5: found in the paper (Section 7.2.1, Synthetic ETF Formulation); our own choice: Using adjusted closes
- Rule 6: found in the paper (Section 7.2.1, Synthetic ETF Formulation); our own choice: The 252-session lookback and holding decision-date weights fixed over it
- Rule 7: found in the paper (Section 7.2.2, Efficient Portfolio Optimization)
- Rule 8: found in the paper (Section 7.2.3, Software Architecture Overview)
- Rule 9: found in the paper (Section 7.2.3 and Table 7.1); our own choice: Merging the third-Friday basket restructure into the monthly trade and re-clustering monthly

## Notes from extraction to coding
Sort the eligible tickers alphabetically before clustering so ties are broken the same way every time (merge the pair with the lowest indices first). Implement complete linkage in numpy with the Lance-Williams update d(new,k) = max(d(i,k), d(j,k)) on a distance matrix of about 500 by 500 with an infinite diagonal. Single-stock sectors are expected and stay as they are. For the minimum-variance step, use a deterministic solver, such as an active-set method or accelerated projected gradient on the simplex run to tight convergence. Rescale the covariance matrix (for example by its mean diagonal) first to avoid numerical problems. Set weights below 1e-6 to 0 and renormalise. Take the figures from the latest fiscal year available in the annual data, not from quarterly data. Two share classes of one company have identical figures and will fall in the same sector; no special handling is needed. If fewer than 100 stocks are eligible on a date, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review learned-sectors-weerawarana-2019 --match yes` (or `--match no --note "..."`)
