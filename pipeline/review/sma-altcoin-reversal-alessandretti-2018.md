# Altcoin Reversal to a Moving Average, Measured in Bitcoin (`sma-altcoin-reversal-alessandretti-2018`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Anticipating cryptocurrency prices using machine learning (Laura Alessandretti, Abeer ElBahrawy, Luca Maria Aiello, Andrea Baronchelli, 2018). https://arxiv.org/abs/1805.08550
- Found by: arxiv (`arxiv:1805.08550#moving-average-forecast-portfolio`); text used: full text (https://arxiv.org/html/1805.08550), read in memory, references and proofs removed (11,340 characters)
- One of several strategies in this paper: Moving-average forecast portfolio: Forecast each altcoin's Bitcoin price as its average over the last w days (w from 2 to 29), and each day buy in equal weights the top n coins with positive predicted returns, choosing w and n by past Sharpe ratio. This is the paper's benchmark portfolio, which acts as a short-term reversal rule.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests its moving-average benchmark as a portfolio, and daily crypto prices and volumes are enough to compute it. The copy is loose: it covers a small set of surviving coins and trades one day later than the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Results, opening paragraph); our own choice: The list of 22 altcoins
- Rule 2: found in the paper (Results, opening paragraph)
- Rule 3: found in the paper (Materials and Methods, Forecasting algorithms, Baseline method)
- Rule 4: found in the paper (Results, Parameter setting, Baseline strategy); our own choice: The range of n from 1 to 22
- Rule 5: found in the paper (Materials and Methods, Evaluation); our own choice: Equal split among fewer than n qualifying coins; zero return when none qualifies
- Rule 6: found in the paper (Conclusion); our own choice: Tie-breaking by smallest w then smallest n
- Rule 7: found in the paper (Conclusion); our own choice: Expressing Bitcoin-denominated returns with a short BTC-USD leg
- Rule 8: found in the paper (Materials and Methods, Evaluation)

## Notes from extraction to coding
Yahoo volume for -USD crypto pairs is already in USD, so do not multiply it by price. A coin with a missing price or volume on day d is not eligible that day. A moving average needs all w prices to be present. If a held coin has no price on the following day, count its return as 0 in the simulated history.

The simulated history for parameter selection uses the paper's timing (selection at close j-1, return in Bitcoin from j-1 to j), not the engine's one-day execution lag. Days with an empty portfolio count as zero returns. The history starts with the return dated 2016-01-01.

Sharpe uses the sample standard deviation (ddof=1) with no annualisation. Skip (w, n) pairs with zero standard deviation. If none is defined, return all zeros.

Vectorise: for each w, sort each day's positive predicted returns once (stable sort, ties in universe order), take cumulative sums of the next-day returns in that order, and divide by min(n, number of positive coins). Every simulated return depends only on data up to its own date, so there is no look-ahead.

BTC-USD gets weight -1 only when at least one coin is held, so gross exposure is exactly 2. Guard against floating-point sums slightly above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sma-altcoin-reversal-alessandretti-2018 --match yes` (or `--match no --note "..."`)
