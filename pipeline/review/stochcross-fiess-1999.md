# Stochastic %K/%D Crossover on the Dollar against the Euro and Yen (`stochcross-fiess-1999`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Technical Analysis in the Foreign Exchange Market: A Cointegration-Based Approach (Norbert M. Fiess, Ronald R. MacDonald, 1999). https://doi.org/10.17578/3-3-1
- Found by: openalex (`doi:10.17578/3-3-1#stochastic-k-d-crossover`); text used: full text (https://doi.org/10.17578/3-3-1), read in memory, references and proofs removed (5,036 characters)
- One of several strategies in this paper: Stochastic %K/%D crossover: Daily rule on EUR and JPY futures, quoted as foreign currency per dollar: %K over 14 days and %D its 3-day average. Long the dollar when %K rises above %D, short when %K falls below %D.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states the %K/%D crossover rule in full and reports its returns on both currencies, and EUR and JPY futures provide the daily high, low and close it needs. Its signal reacts to short-term turns in %K, so it is distinct from the 70/30 level rule and the 10/20-day average rule already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: No Sharpe ratio is reported. Table 7 (p. 166), Stochastic Crossover column, gives annual returns including transaction costs and net interest of -4.44% for USDDEM and -10.25% for USDJPY, with no combined figure for the two.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section VI, transaction costs, p. 164; data in Section III); our own choice: Use of CME futures and inversion of their prices to foreign currency per dollar.
- Rule 2: found in the paper (Section II, equation (1), p. 149); our own choice: Keeping the previous %K when the range is zero.
- Rule 3: found in the paper (Section II, p. 150)
- Rule 4: found in the paper (Section VI, p. 163); our own choice: Keeping the previous position on an exact tie.
- Rule 5: found in the paper (Section VI, p. 164); our own choice: Equal 50% notional per currency and issuing new weights only when a signal changes.

## Notes from extraction to coding
Compute on the inverted series; do not use 100 minus the %K of the futures quote, which differs slightly. Invert before taking the rolling max and min (inverted high = 1/low). Do not clip %K if a settlement falls slightly outside the day's high-low range. Back-adjustment is harmless because %K is a ratio within the window.

For each currency, the position is the sign of the most recent non-zero (%K - %D) up to today. Derive it from history so the function stays deterministic. Compare with a small tolerance (for example 1e-9) to detect ties. At least 16 sessions are needed for the first %D.

On the first decision date, issue the weights for both currencies. After that, return no change unless either currency's position differs from the previous session's. If a high or low is missing on a day, skip that day for that market in the rolling window and keep the previous position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review stochcross-fiess-1999 --match yes` (or `--match no --note "..."`)
