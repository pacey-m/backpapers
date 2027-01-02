# Commodity Futures Momentum (3-Month Formation, 1-Month Hold) (`commodity-momentum-zhang-2020`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Do momentum and reversal strategies work in commodity futures? A comprehensive study (Hanxiong Zhang, Andrew Urquhart, 2020). https://doi.org/10.1108/rbf-05-2019-0067
- Found by: openalex (`doi:10.1108/rbf-05-2019-0067`); text used: full text (https://openresearch.surrey.ac.uk/view/delivery/44SUR_INST/12147159820002346/13147159810002346), read in memory, references and proofs removed (11,033 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests long-short momentum portfolios on commodity futures using only past prices, and 23 of its 29 markets are available as CME futures. The main entry is the Jegadeesh-Titman version with a 3-month formation and 1-month holding period, which the authors carry forward into their later analysis.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data); our own choice: Use of 23 CME futures and the requirement of a price at both month-ends.
- Rule 2: found in the paper (Section 3.1.2; the 3-month window is the JT version in Table 2 and Section 4.2; Section 2 for the rolled excess-return series)
- Rule 3: found in the paper (Section 3.1.2); our own choice: Rounding of the group size.
- Rule 4: found in the paper (Section 3.1.3, closing paragraphs on JT and GH); our own choice: Scaling of 100% of NAV on each side.
- Rule 5: found in the paper (Section 3.1.3, last paragraphs)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The signal is a plain ratio of front-contract month-end closes, which can include price gaps at each roll. The paper ranks on excess-return indices, which earn the rolled position's return. Rank on the 3-month compounded return of the held, rolled contracts (roll yield included, roll gaps excluded). (the paper: "theoretical return from investing in nearby S&P GSCI futures and rolling them")

## Notes from extraction to coding
Take month-end closes as the last available close of each calendar month in the history up to the decision date; the decision date is itself the current month-end. Four month-end observations are needed (t and t-3). The engine's futures series are already back-adjusted for rolls, so close[t] / close[t-3] - 1 is the compounded return of the rolled position; do not add the roll-yield series to it. Drop markets with a missing value at either end before ranking. A stale close of a few days within the month is acceptable, but a market with no price in the month-end month should be excluded. Use n = int(0.3 * N + 0.5). Break ties by the order of the instrument list. If fewer than 4 markets are rankable, hold nothing. Make sure floating-point rounding does not push gross exposure above 2.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-momentum-zhang-2020 --match yes` (or `--match no --note "..."`)
