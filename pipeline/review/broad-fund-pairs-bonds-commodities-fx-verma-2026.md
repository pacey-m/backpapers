# Pairs Trading Broad Bond, Commodity and Currency Funds Against Their Parts (`broad-fund-pairs-bonds-commodities-fx-verma-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Cost of Waiting When Mean Reversion Fails to Pay What Investors Capture after Execution and Costs (Ajay Kumar Verma, Shravya Barkam, 2026). https://arxiv.org/abs/2612.49486
- Found by: arxiv (`arxiv:2612.49486#broad-bond-commodity-and-currency-fund-pairs`); text used: full text (https://arxiv.org/html/2612.49486), read in memory, references and proofs removed (5,041 characters)
- One of several strategies in this paper: Broad bond, commodity and currency fund pairs: The same rule on pairs of a broad non-equity fund and one of its parts (aggregate bonds against corporates or Treasuries, broad commodities against agriculture or energy, a currency basket against the euro), long-short with daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper applies its 60-day pairs rule to broad bond, commodity and currency fund pairs and reports their results, and the signal needs only daily prices. Its list of pairs is in an appendix that is not in the text, so the instruments are largely our choice and the copy is graded low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2 and Table 1); our own choice: The specific 20 tickers pairs; the paper gives only counts per type and one example each.
- Rule 2: found in the paper (Section 3.3); our own choice: Regression with intercept on simple returns; no new trade if h is not positive.
- Rule 3: found in the paper (Section 3.3, Equation (2); Section 8.2); our own choice: Deflating by BIL, excluding day t from the 60-day window and using the sample standard deviation.
- Rule 4: found in the paper (Section 3.2); our own choice: The measure of volume and the 100,000 dollar threshold.
- Rule 5: found in the paper (Section 3.3); our own choice: One position per pair at a time.
- Rule 6: found in the paper (Section 3.3); our own choice: No new entry on the day of an exit signal.
- Rule 7: found in the paper (Table 8 note, Section 7.3); our own choice: Applying equal capital to these 20 pairs, netting weights and trading only on days with a state change.

## Notes from extraction to coding
The universe includes BIL as a signal-only instrument; its weight is always 0.

Rebuild each pair's state deterministically by running the state machine forward over the history from the first session of 2017, the first year with two full calendar years (2015-2016) for the hedge. Positions open at the start of 2018 then carry in.

For each day, h is the one for that day's calendar year when the pair is flat. Once a signal occurs, store that h and use it for the whole trade, both for the 60-session window of the exit score and for the position weights, even across a year end.

A signal on day t is a position from the decision on day t. The first exit check is on day t+1.

Skip a pair on a day if any of the needed prices (B, P, BIL) is missing in the window, or if the standard deviation is zero. An open position then stays as it is.

Net the weights by ticker across pairs. Return 'no change' when no pair's state changed on the decision date. On the first decision date, send the full target.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review broad-fund-pairs-bonds-commodities-fx-verma-2026 --match yes` (or `--match no --note "..."`)
