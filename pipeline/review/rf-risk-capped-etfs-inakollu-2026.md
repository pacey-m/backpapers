# Random-Forest Volatility Weights with a VaR Cap on US Equity ETFs (`rf-risk-capped-etfs-inakollu-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Assessing the Impact of Machine Learning on Investment Risk Evaluation in AI-Powered Financial Decision-Making (Manikantha Varaprasad Inakollu, Саулет Ербулатовна Сибанбаева, Aigul Bakkozhaevna Bildebayeva, Rakhat Kalmakhambetovna Arzikulova, Ainur Akylbekovna Ashimova, Jaga Desh, 2026). https://doi.org/10.1922/comdem.v4i1s.19846
- Found by: openalex (`doi:10.1922/comdem.v4i1s.19846`); text used: full text (https://comdem.org/index.php/comdem/article/download/19846/13186), read in memory, references and proofs removed (12,270 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a portfolio rule on SPY, QQQ and IWM and reports its result, and Random Forest, the first model it defines, can be rebuilt from daily data. It stays the main entry over Gradient Boosting: the authors name no preferred strategy and find no significant return differences among the four, so a higher total return is no ground for choosing. The existing Treasury, gold and crude oil futures entry should be checked, because this paper's text tests no futures or any of those markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.10, p. 1084)
- Rule 2: found in the paper (Section 3.2, p. 1081); our own choice: The exact observation days (first session of the week and first Thursday or Friday session).
- Rule 3: found in the paper (Section 3.3, p. 1081)
- Rule 4: found in the paper (Section 3.3, p. 1081)
- Rule 5: found in the paper (Section 3.4, p. 1081); our own choice: Quarterly re-estimation also before the paper's test period, and requiring 540 rows with known targets before trading.
- Rule 6: found in the paper (Section 3.5.1, p. 1081); our own choice: All six predictors considered at each split.
- Rule 7: found in the paper (Section 3.3, p. 1081)
- Rule 8: found in the paper (Section 3.10, p. 1084)
- Rule 9: found in the paper (Section 3.10, p. 1085); our own choice: Excess is shared in proportion to the initial weights.
- Rule 10: found in the paper (Section 3.10, p. 1085); our own choice: Pearson correlation of log returns.
- Rule 11: found in the paper (Section 3.10, p. 1085)
- Rule 12: found in the paper (Section 3.2, p. 1081)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules use Random Forest (37.15% net). The paper's headline constrained strategy is Gradient Boosting (42.19%, best mean/SD), and it is computable. Use GradientBoostingRegressor: 200 iterations, learning rate 0.05, depth 3, minimum leaf 5, squared-error loss, seed 42; predictors, targets and portfolio rules unchanged. (the paper: "Gradient Boosting achieved the highest cumulative return among the")

## Notes from extraction to coding
Request all history from 2015 (expanding window). Use rebalance D and return 'no change' on non-observation sessions. The first model needs about 1,450 sessions of history; declare the warm-up so that the backtest starts when it can first be fitted, not with years of cash.

Observation dates: using only dates up to the current one, a session is an observation if it is the first session of its ISO week, or if its weekday is Thursday or Friday and no earlier session of that ISO week was a Thursday or Friday. Forward-fill a missing VIX close.

Rows: observation index 0 is the first in 2015, and training rows start at index 60. At a refit on observation index q, use rows s = 60..q-1, whose targets end at q or earlier. The refit date is the first observation date of the current quarter. Derive it from the data rather than from call order, and cache the fitted forests by (quarter, ETF). The 540-row condition is tested at that refit date.

Forest: numpy only. Draw n rows with replacement for each tree from a generator seeded deterministically from 42 (plus quarter and ETF index), and count repeated rows toward the leaf minimum of 5. Split thresholds are midpoints between distinct sorted values. Stop at depth 8, when no split leaves 5 samples on each side, or when the node's target is constant. Scaling the target (for example by 1e4) for numerical stability is fine if the forecast is scaled back. About 200 trees x 3 ETFs x 25 quarters are needed, so vectorise the split search (presort, cumulative sums).

When scaled, the weights sum to less than 1 and are not renormalised.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rf-risk-capped-etfs-inakollu-2026 --match yes` (or `--match no --note "..."`)
