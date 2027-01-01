# Random-Forest Risk-Capped Weights on Treasury, Gold and Crude Oil Futures (`rf-var-cap-futures-inakollu-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Assessing the Impact of Machine Learning on Investment Risk Evaluation in AI-Powered Financial Decision-Making (Manikantha Varaprasad Inakollu, Саулет Ербулатовна Сибанбаева, Aigul Bakkozhaevna Bildebayeva, Rakhat Kalmakhambetovna Arzikulova, Ainur Akylbekovna Ashimova, Jaga Desh, 2026). https://doi.org/10.1922/comdem.v4i1s.19846
- Found by: openalex (`doi:10.1922/comdem.v4i1s.19846#random-forest-risk-capped-weights-across-futures-asset-class`); text used: full text (https://comdem.org/index.php/comdem/article/download/19846/13186), read in memory, references and proofs removed (12,270 characters)
- One of several strategies in this paper: Random-forest risk-capped weights across futures asset classes: Twice-weekly random-forest volatility forecasts (return-based predictors only, without the VIX), inverse-volatility weights, 50% cap and 1.5% VaR cap, applied to 10-year Treasury (ZN=F), gold (GC=F) and WTI crude (CL=F) futures.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's random-forest risk-capped weighting needs only past prices, so it can be applied to Treasury, gold and crude oil futures. Those markets give different returns from the US equity ETF entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.10, p. 1084); our own choice: ZN=F, GC=F and CL=F futures replace the three ETFs
- Rule 2: found in the paper (Section 3.2, p. 1081); our own choice: the two weekly decision days
- Rule 3: found in the paper (Section 3.3, p. 1081); our own choice: omission of the VIX predictor
- Rule 4: found in the paper (Section 3.3, p. 1081)
- Rule 5: found in the paper (Section 3.5.1, p. 1081); our own choice: all predictors considered at each split (the library default)
- Rule 6: found in the paper (Section 3.4, p. 1081); our own choice: rolling cap of 200 rows and minimum of 150
- Rule 7: found in the paper (Section 3.3, p. 1081)
- Rule 8: found in the paper (Section 3.10, p. 1084)
- Rule 9: found in the paper (Section 3.10, p. 1085); our own choice: proportional redistribution of the excess
- Rule 10: found in the paper (Section 3.10, p. 1085)
- Rule 11: found in the paper (Section 3.10, p. 1085)

## Notes from extraction to coding
Observation dates: a session qualifies if its ISO (year, week) differs from the previous session's, or if its weekday is >= 3 (Thursday) and the previous session in the same week had weekday < 3. This uses only past dates. Compute interval returns by compounding daily returns, or as log ratios of the back-adjusted closes at observation dates. Drop rows with non-finite or non-positive prices.

Training: a row at observation k has predictors at k and target r_{k+1}^2. It is eligible if date k+1 <= cutoff, where the cutoff is the last observation date before the current calendar quarter. Rows need 60 prior interval returns. Take the latest 200 eligible rows. The fit then depends only on the cutoff, so cache it by (cutoff, market).

Forest in numpy: create np.random.RandomState(42) afresh for each market and fit. Each tree draws n rows with replacement. At each node, search all 5 features, with candidate thresholds at midpoints between distinct sorted values. Both children need at least 5 samples (bootstrap duplicates count). Choose the split with the largest reduction in the sum of squared errors, breaking ties by lowest feature index and then lowest threshold. Stop at depth 8, when no valid split exists, or when the targets are constant. Multiply targets by 1e4 while fitting and divide predictions by 1e4, for numerical stability. Use cumulative sums for the split search to keep it fast.

Correlation: use the last 60 interval returns up to and including the current date, on dates common to all three markets. The first call should take a position on the first observation date it sees. If that call falls between observation dates, return no change.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 760 needs 6 more sessions before 2015-01-02; reduce lookback or move config.DATA_START earlier

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rf-var-cap-futures-inakollu-2026 --match yes` (or `--match no --note "..."`)
