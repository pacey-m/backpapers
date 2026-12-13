# Machine Forecast Disagreement in Cryptocurrencies (Long Low-Disagreement, Short High-Disagreement) (`mfd-crypto-chu-2026`)

- Outcome: **published** on 2026-12-13 (AI-generated, unverified)
- Paper: Machine Forecast Disagreement in the Cryptocurrency Market (Gang Chu, Dehua Shen, Zhaobo Zhu, 2026). https://doi.org/10.1017/s0022109026103408
- Found by: openalex (`doi:10.1017/s0022109026103408`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The disagreement signal comes from return forecasts that several models make from a shared set of features, and the abstract says past-return variables drive it. A price-only version can therefore be built: an ensemble of simple models fitted on past-return features of crypto pairs. Only the abstract is available, so every detail is assumed and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly decision dates are the last session of each week. Build the feature panel by sampling the daily close series at the weekly decision dates and at the matching lagged days (7, 14 and 28 calendar days back; crypto sessions are calendar days). A coin counts for a given week only if it has all 28 days of history for its features. It counts as a training observation only if its 7-day forward return is also known. Rank-standardise each feature with pandas rank (average method), then compute (rank-1)/(n-1) - 0.5. For kNN, if the training set has fewer than 25 observations, use all of them. Break Euclidean distance ties by order of appearance, for example with a stable argsort. Solve OLS/ridge with numpy.linalg.lstsq, or with solve on (X'X + lambda I), for determinism. Before fitting each model, drop rows with any NaN. Exclude a coin from the MFD sort if any model's forecast for it is NaN. Tercile size is floor(n/3). Break MFD ties by ticker order with a stable sort. If a ticker such as EOS-USD has gaps or stops updating on Yahoo, treat its missing days as unavailable rather than forward-filling for more than 3 days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mfd-crypto-chu-2026 --match yes` (or `--match no --note "..."`)
