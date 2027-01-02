# Random-Forest Volatility Weights with a VaR Cap on SPY, QQQ and IWM (`rf-risk-capped-etfs-inakollu-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Assessing the Impact of Machine Learning on Investment Risk Evaluation in AI-Powered Financial Decision-Making (Manikantha Varaprasad Inakollu, Саулет Ербулатовна Сибанбаева, Aigul Bakkozhaevna Bildebayeva, Rakhat Kalmakhambetovna Arzikulova, Ainur Akylbekovna Ashimova, Jaga Desh, 2026). https://doi.org/10.1922/comdem.v4i1s.19846
- Found by: openalex (`doi:10.1922/comdem.v4i1s.19846`); text used: full text (https://comdem.org/index.php/comdem/article/download/19846/13186), read in memory, references and proofs removed (12,270 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and reports a long-only portfolio rule on SPY, QQQ and IWM (its only traded market) that daily prices and the VIX can rebuild. It names no main forecaster, so we take Random Forest, the first it defines in full, and not Gradient Boosting, which is singled out only for its higher return.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, Dataset and Sample); our own choice: Which sessions are the observation dates (evenly spaced within each year).
- Rule 2: found in the paper (Section 3.3, Data Preparation and Predictors); our own choice: Reading the second predictor as the absolute return; ddof of 1 follows from 'sample' standard deviation.
- Rule 3: found in the paper (Section 3.3, Data Preparation and Predictors); our own choice: Requiring the paper's initial 540 training rows before the first trade.
- Rule 4: found in the paper (Section 3.4, Chronological Data Partition and Re-estimation); our own choice: Re-estimating on the first observation of each quarter, and doing so from 2021.
- Rule 5: found in the paper (Section 3.5.1, Random Forest Regression); our own choice: All predictors at each split (the scikit-learn default, not stated in the paper). Random Forest as the forecaster, being the first of the four the paper defines.
- Rule 6: found in the paper (Section 3.10, Risk-Constrained Portfolio Evaluation)
- Rule 7: found in the paper (Section 3.10, Risk-Constrained Portfolio Evaluation); our own choice: Proportional, iterative redistribution of the excess.
- Rule 8: found in the paper (Section 3.10, Risk-Constrained Portfolio Evaluation); our own choice: The correlation window ends with the current interval return.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules use Random Forest forecasts. Among the constrained strategies, the paper's abstract and conclusion single out Gradient Boosting (42.19%, best mean/SD; RF 37.15%). Use per-ETF Gradient Boosting: 200 boosting stages, learning rate 0.05, depth 3, minimum leaf 5, squared-error loss, seed 42. Keep the same predictors and portfolio rules. (the paper: "Gradient Boosting achieved the highest cumulative return among the constrained strategies")

## Notes from extraction to coding
The paper year is 2026 (online 18 December 2026), although the journal issue is dated 2027.

Observation dates: derive k from the price index, counting sessions within each calendar year from the first session (history begins with the first session of 2015). Test today's date with the same formula; no future dates are needed. A 253-session year gives 101 observations.

History and start: the strategy needs all history since 2015 (expanding window). The first trade should be the first observation of 2021, and the backtest should start there rather than sit in cash from 2018. At that date rows 60 to about 600 have known targets. Apply the 540-row test to the quarter's training set.

Training set: it depends only on the quarter's first observation date, never on when the function is first called. Cache the fitted forests by (ticker, quarter).

Forest: to mimic scikit-learn, draw n indices with replacement, use the draw counts as sample weights, and apply the 5-row leaf minimum to distinct rows. Split thresholds are midpoints between adjacent distinct feature values. Stop at depth 8, when no valid split exists, or when the node target is constant. Create numpy.random.RandomState(42) afresh for each fit so results are reproducible. The targets are very small (around 1e-4), so do not use an absolute tolerance that blocks splits; scaling targets by 1e4 for fitting and back afterwards is safe.

Speed: about 24 quarters x 3 ETFs x 200 trees with up to about 1,100 rows. Vectorise the split search with cumulative sums over pre-sorted features.

If VaR is 0, use a scale of 1. Always give ^VIX a weight of 0. Return 'no change' on non-observation days so that weights drift.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rf-risk-capped-etfs-inakollu-2026 --match yes` (or `--match no --note "..."`)
