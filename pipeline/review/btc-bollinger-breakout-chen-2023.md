# Bitcoin 21-Day, 3-Sigma Bollinger Band Breakout (`btc-bollinger-breakout-chen-2023`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Testing the Applicability of the Technical Trading Strategy in the Cryptocurrency Market (Anzhi Chen, Zigan Wang, Mengxin Yang, 2023). https://doi.org/10.12691/jfe-11-4-2
- Found by: openalex (`doi:10.12691/jfe-11-4-2#bitcoin-bollinger-band-rule-21-days-3-standard-deviations`); text used: full text (https://pubs.sciepub.com/jfe/11/4/2/jfe-11-4-2.pdf), read in memory, references and proofs removed (2,522 characters)
- One of several strategies in this paper: Bitcoin Bollinger Band rule (21 days, 3 standard deviations): Daily, BTC only, long or cash: signals come from the close moving beyond bands 3 standard deviations around its 21-day simple moving average. The paper likens the rule to a support-resistance breakout (long above the upper band, out below the lower band).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper backtests a 21-day, 3-standard-deviation Bollinger Band rule on Bitcoin and reports its results, and daily closes are enough to compute it. It is a volatility-breakout signal, distinct from the moving-average crossover and RSI entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.519, annual return: 0.88059, annual vol: None
- Where: Table 5, BTC/USDT, bbands(21, 3), in-sample (August 2017 to 20 December 2021), best of 15 variants. Out of sample (to October 2023) the same table gives a Sharpe ratio of 0.276 and an annualised return of 12.826%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.3 and Section 7.1.2 (Table 5)); our own choice: Population standard deviation and inclusion of the current close; the 21-day window and multiplier of 3 are the paper's best variant in Table 5.
- Rule 2: found in the paper (Section 4.3); our own choice: Reading the rule as a breakout by analogy with support-resistance; zero percentage margin and one-day confirmation.
- Rule 3: found in the paper (Section 7, opening paragraph); our own choice: Applying the support-resistance downside break as an exit to cash.
- Rule 4: found in the paper (Section 4.3); our own choice: Holding the position between signals, full NAV weighting as the reading of a capacity of one, and taking the initial state from the history since 2015.
- Rule 5: found in the paper (Section 7, opening paragraph); our own choice: Execution at the next session's close; no stops or holding period.

## Notes from extraction to coding
Compute the rolling 21-close mean and standard deviation (ddof=0) over the whole history passed in. Mark +1 where close > mean + 3*std and 0 where close < mean - 3*std, then forward-fill the last mark. The target weight is 1.0 if the last mark is a buy, else 0.0. Days with fewer than 21 closes give no signal. Drop missing closes before rolling. Because the current close is inside the window, a 3-sigma break is possible but infrequent, so signals will be sparse.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-bollinger-breakout-chen-2023 --match yes` (or `--match no --note "..."`)
