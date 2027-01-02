# Cointegrated Stock Pairs Traded with Optimised Bollinger Bands (`pairs-bollinger-huang-2018`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Pairs trading strategies in a cointegration framework: back-tested on CFD and optimized by profit factor (Zhe Huang, Franck Martin, 2018). https://doi.org/10.1080/00036846.2018.1545080
- Found by: openalex (`doi:10.1080/00036846.2018.1545080`); text used: full text (https://halshs.archives-ouvertes.fr/halshs-01566803/document), read in memory, references and proofs removed (3,277 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a pairs trading strategy on US stocks (cointegrated pairs traded with Bollinger Bands on the spread) that daily closes can compute. It is a loose copy, because the 152-stock list, the visual pair check and the 2012-2014 training window cannot be reproduced.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2.4, Parameter optimization); our own choice: Rolling the split forward every 17 months from January 2019
- Rule 2: found in the paper (Section 2.2, Results); our own choice: The 100 most traded S&P 500 members by median dollar volume
- Rule 3: found in the paper (Section 2.1, Principals); our own choice: One lag and testing both regression directions
- Rule 4: found in the paper (Section 2.2, Results); our own choice: The -3.67 cut-off, positive hedge ratio and ranking in place of the visual check
- Rule 5: found in the paper (Section 2.2, Results)
- Rule 6: found in the paper (Section 3.2.3, Bollinger Bands strategy); our own choice: Population standard deviation and training bands limited to in-window data
- Rule 7: found in the paper (Section 3.2.1, Percentage strategy, and Tables 3-4); our own choice: Requiring stop-loss and take-profit to lie on the correct side of the entry
- Rule 8: found in the paper (Section 3.1, Performance indicators); our own choice: Side-by-side search, fill at the signal close, no costs, drawdown floor and dropping pairs that never trade
- Rule 9: found in the paper (Section 3.2.1, Percentage strategy); our own choice: No entry when z is already beyond the stop level
- Rule 10: found in the paper (Section 3.2.1, Percentage strategy)
- Rule 11: found in the paper (Section 4.1, Performance ranking); our own choice: Fresh crossing for re-entry and closing pairs whose stock leaves the universe
- Rule 12: found in the paper (Section 3.1, Performance indicators); our own choice: The size of the common unit, the gross cap and updating weights only on trade days

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules fit one mirrored set of levels for both sides. The paper has separate buy and sell entry, stop-loss and take-profit levels, each with its own range in Tables 2-4, and nothing forces merging them. Optimise the buy-side and sell-side levels separately for each pair, sharing the Bollinger period N. (the paper: "It has 6 levels: sell-entry, sell-stop-loss, sell-take-profit, buy-entry")
- The rules give every pair equal gross exposure. The paper defines a pair position as a fixed share unit (one share of A, x of B; 10-share lots) and adds these in one account; mean pair profit times pair count equals the total. Size each open pair by the same number of A shares, so exposure scales with price A plus x times price B. (the paper: "A pair is composed of 1 stock A and x stock B")

## Notes from extraction to coding
Keep state in the strategy object. The selected pairs, x, N, the six levels, u and the open positions must be computed or kept from the formation date. Do not recompute an old formation from a later day's member columns, because removed stocks would be missing. If the first call comes after a scheduled formation date, form on the data truncated to the most recent scheduled date if possible, then replay the signals up to today.

Formation dates are the last sessions of January 2019, June 2020, November 2021, April 2023, September 2024, February 2026, July 2027, and so on. If slightly fewer than 756 rows are available at the first one, use all of them.

Vectorise the work. The Dickey-Fuller test on about 9,900 ordered pairs is a small regression per pair (regress de_t on e_{t-1} and de_{t-1}; a constant is optional since residuals have mean zero). Each side has 176 valid (entry, stop, take-profit) triples for each of 22 values of N: loop over days and hold positions as arrays over triples and N. Then run one two-sided simulation per N (22 per pair). Compute rolling mean and standard deviation with cumulative sums or pandas rolling.

Training P&L per day is position(t-1) times the change in e, with position +1 for a bought pair and -1 for a sold one. Drawdown is measured from the running peak of cumulative P&L, starting at 0. Ties in the score: smaller absolute entry level, then smaller absolute stop level, then the take-profit nearest the start of the paper's range (-2 for sells, 2 for buys); among N, the smallest. The best combination that trades is used even if its score is negative. If a side has no trading combination at some N, that side opens no trades at that N.

At a formation date, close all old positions first; new entries can only start from crossings on later sessions. u uses only the pairs that survive the optimiser. On a day with no opening or closing, return 'no change'. A stock counts as having left the universe only if its column is absent or NaN on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pairs-bollinger-huang-2018 --match yes` (or `--match no --note "..."`)
