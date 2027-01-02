# MACD Trend on Large Caps with GT-Score Walk-Forward Period Selection (`macd-gtscore-sheppert-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The GT-Score: A Robust Objective Function for Reducing Overfitting in Data-Driven Trading Strategies (Alexander Sheppert, 2026). https://arxiv.org/abs/2602.00080
- Found by: arxiv (`arxiv:2602.00080#macd-trend-with-gt-score-walk-forward-selection`); text used: full text (https://arxiv.org/html/2602.00080), read in memory
- One of several strategies in this paper: MACD trend with GT-Score walk-forward selection: Daily MACD trend-following on large S&P 500 stocks, with the fast, slow and signal periods chosen per stock by the GT-Score using 25-draw random search on a 4-year training window, re-chosen yearly and traded after a 30-day embargo.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests MACD as one of its three strategies, and it can be built from daily closes on S&P 500 members. Its trend signal is distinct from the RSI reversal entry, but the crossover rule, parameter ranges and several score details are not stated, so it is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1); our own choice: point-in-time yearly ranking, complete-history requirement, leavers not replaced
- Rule 2: found in the paper (Section 2.3); our own choice: calendar-year alignment, overlapping halves, full weight for the first selection
- Rule 3: found in the paper (Section 2.2); our own choice: signal-line crossover rule, long-only, EMA convention
- Rule 4: found in the paper (Section 2.5); our own choice: parameter ranges, seed 42, same draws for all stocks
- Rule 5: found in the paper (Section 3.4); our own choice: trade timing, window-edge handling, no costs in training
- Rule 6: found in the paper (Section 3.4); our own choice: definitions of the benchmark mean, r2 and downside deviation
- Rule 7: found in the paper (Section 3.2); our own choice: tie-break and cash when all sets are penalised
- Rule 8: our own choice: equal slices per stock, cash when flat, daily check with next-close execution

## Notes from extraction to coding
- Selections need only closes up to 31 December of Y-1. The market-value ranking is taken on the selection date.
- The engine passes only the current date's market values and members. If the selection-date ranking cannot be stored deterministically, approximate a member's market value on the selection date as current market value * (close on selection date / current close), ranking members that have the full training history. Never use data after the decision date.
- Request the full history available (expanding window). By 2026 the older live selection needs data from four years before its year. Selection 2020 needs closes from the first session of 2016; allow for the first session being 4 January.
- Treat a training window as complete if the stock has a close on its first and last sessions and no long gaps. Skip members with no market value.
- Draws: rng = np.random.default_rng(42); for each of 25 sets draw fast = rng.integers(5, 21), slow = rng.integers(21, 61), signal = rng.integers(5, 16).
- EMA: pandas ewm(span=n, adjust=False).
- Guard sigma = 0 (infinite loss). r2 is 0 if the cumulative series is constant.
- Cache selections by year; the result must not depend on whether the cache was filled earlier.
- Detect 'no change' by comparing today's target holdings (which stocks are long in which selection) with the previous session's, computed from history. Always send weights on the first session of the backtest and on selection dates.
- Before 31 January 2020 there is no selection: hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macd-gtscore-sheppert-2026 --match yes` (or `--match no --note "..."`)
