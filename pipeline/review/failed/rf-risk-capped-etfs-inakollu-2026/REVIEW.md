# Random-Forest Volatility Weights with a VaR Cap on SPY, QQQ and IWM (`rf-risk-capped-etfs-inakollu-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Assessing the Impact of Machine Learning on Investment Risk Evaluation in AI-Powered Financial Decision-Making (Manikantha Varaprasad Inakollu, Саулет Ербулатовна Сибанбаева, Aigul Bakkozhaevna Bildebayeva, Rakhat Kalmakhambetovna Arzikulova, Ainur Akylbekovna Ashimova, Jaga Desh, 2026). https://doi.org/10.1922/comdem.v4i1s.19846
- Found by: openalex (`doi:10.1922/comdem.v4i1s.19846`); text used: full text (https://comdem.org/index.php/comdem/article/download/19846/13186), read in memory, references and proofs removed (12,270 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a risk-constrained portfolio on SPY, QQQ and IWM that can be rebuilt from daily closes and the VIX. It names no main model, so the random-forest version is taken as the first machine-learning model defined in full, not Gradient Boosting for its higher return; the text trades no Treasury, gold or crude oil futures, so the library's futures entry from this paper should be checked.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.10)
- Rule 2: found in the paper (Section 3.2); our own choice: Which sessions are the 100 observations of each year.
- Rule 3: found in the paper (Section 3.3); our own choice: Reading the second predictor as the absolute return.
- Rule 4: found in the paper (Section 3.3)
- Rule 5: found in the paper (Section 3.5.1); our own choice: All six predictors considered at every split.
- Rule 6: found in the paper (Section 3.4); our own choice: Starting the portfolio right after the training sample instead of in 2023.
- Rule 7: found in the paper (Section 3.4); our own choice: Re-estimation on the first observation of each quarter, also during 2021-2022.
- Rule 8: found in the paper (Section 3.3)
- Rule 9: found in the paper (Section 3.10)
- Rule 10: found in the paper (Section 3.10); our own choice: Proportional redistribution of the excess.
- Rule 11: found in the paper (Section 3.10)
- Rule 12: found in the paper (Section 3.10)
- Rule 13: found in the paper (Section 3.2); our own choice: Letting positions drift between observation dates.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules use Random Forest, but the abstract, results and conclusion headline Gradient Boosting as the best constrained strategy. Use per-ETF Gradient Boosting: 200 iterations, learning rate 0.05, depth 3, minimum leaf 5, squared-error loss, seed 42, with the same predictors, re-estimation and allocation. (the paper: "Gradient Boosting achieved the highest cumulative return among the")

## Notes from extraction to coding
Ask for the full history from 2015-01-02, because the observation count and the expanding window start there. Integer form of the date rule: q(n) = min((100*n + 251)//252, 100), and session n is an observation when q(n) > q(n-1), with q(0) = 0. Number sessions within each calendar year from the price index. This gives 600 observations for 2015-2020, so the first decision is the 601st observation (the first session of 2021). Return 'no change' before that and on non-observation sessions.

Rows: 1-based observation k has a full set of predictors from k = 61. A fit made at observation c uses rows 61..c-1 (the target of row c-1 is r_c squared). For the first fit this is exactly 540 rows. The fit cutoff is always the first observation date of the current quarter, so the result must not depend on when the function was first called. Cache the forests by ETF and cutoff.

Forest in numpy: create np.random.default_rng(42) afresh for each fit. Each tree draws as many rows as the training set, with replacement. Choose the split with the largest reduction in squared error over all six features, with thresholds midway between consecutive distinct values. Require at least 5 drawn rows (repeats counted, our choice) on each side, allow depth up to 8, split any node with positive variance that permits it, and use the mean target as the leaf value. Use cumulative sums for the split search to keep it fast.

Standard deviations use ddof=1. Carry the last VIX close forward if it is missing on a date. The correlation matrix uses the 60 observation log returns ending at the decision date. ^VIX always gets weight 0.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rf-risk-capped-etfs-inakollu-2026 --match yes` (or `--match no --note "..."`)
