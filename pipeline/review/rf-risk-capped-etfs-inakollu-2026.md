# Random Forest Volatility Weights with a VaR Cap on US Equity ETFs (`rf-risk-capped-etfs-inakollu-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Assessing the Impact of Machine Learning on Investment Risk Evaluation in AI-Powered Financial Decision-Making (Manikantha Varaprasad Inakollu, Саулет Ербулатовна Сибанбаева, Aigul Bakkozhaevna Bildebayeva, Rakhat Kalmakhambetovna Arzikulova, Ainur Akylbekovna Ashimova, Jaga Desh, 2026). https://doi.org/10.1922/comdem.v4i1s.19846
- Found by: openalex (`doi:10.1922/comdem.v4i1s.19846`); text used: full text (https://comdem.org/index.php/comdem/article/download/19846/13186), read in memory, references and proofs removed (12,270 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a complete risk-constrained allocation over SPY, QQQ and IWM, driven by volatility forecasts that use only ETF closes and the VIX. It names no main model among the four, so the first one defined in full (Random Forest) is used, and it can be coded in numpy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, Dataset and Sample); our own choice: Tuesday and Friday observation schedule and holiday handling
- Rule 2: found in the paper (Section 3.3, Data Preparation and Predictors); our own choice: reading the second predictor as the absolute return
- Rule 3: found in the paper (Section 3.3)
- Rule 4: found in the paper (Section 3.4, Chronological Data Partition and Re-estimation); our own choice: history limited to about 700 sessions; refit on the first observation day of the quarter
- Rule 5: found in the paper (Section 3.5.1, Random Forest Regression); our own choice: all six predictors at each split (the library default, not stated)
- Rule 6: found in the paper (Section 3.3)
- Rule 7: found in the paper (Section 3.10, Risk-Constrained Portfolio Evaluation)
- Rule 8: found in the paper (Section 3.10); our own choice: proportional redistribution of the excess
- Rule 9: found in the paper (Section 3.10)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry trades the Random Forest version because it is defined first. The paper's headline constrained strategy is Gradient Boosting, with the highest return and mean/SD. Use GradientBoostingRegressor forecasts: 200 iterations, learning rate 0.05, depth 3, minimum leaf 5, squared-error loss, seed 42; all allocation rules unchanged. (the paper: "Gradient Boosting achieved the highest cumulative return among the
constrained strategies (42.19%).")

## Notes from extraction to coding
Observation series: keep only sessions whose weekday is Tuesday (1) or Friday (4), then compute returns and rolling statistics on that sub-series. Forward-fill ^VIX if it is missing on a day.

Refit date: the first observation day in the current calendar quarter. Cache the fitted forests by that date. If the cache is empty mid-quarter, rebuild using only data up to the refit date. Training rows are t with complete predictors and t+1 <= refit date. If fewer than 100 rows are available, hold cash (our choice).

Forest: use one np.random.RandomState(42) per ETF per fit, and draw n indices with replacement for each tree. For each node, search all six features, with thresholds at midpoints between adjacent distinct sorted values. Choose the split with the largest reduction in squared error, subject to at least 5 samples (counting bootstrap duplicates) on each side. Break ties by the first feature and lowest threshold. Stop at depth 8, when no valid split exists, or when the target is constant. The targets are very small (about 1e-4), so do not use an absolute gain tolerance that would block splits; scaling y by 1e4 during fitting and rescaling the predictions is safe. Vectorise the split search with cumulative sums, because there are about 600 trees per quarterly refit.

Correlation: use the last 60 observation log returns including the current one. If all forecasts are equal or zero, the 1e-5 floor handles it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rf-risk-capped-etfs-inakollu-2026 --match yes` (or `--match no --note "..."`)
