# Bitcoin versus Large Altcoins Pairs Trading (`btc-altcoin-pairs-verma-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Cost of Waiting When Mean Reversion Fails to Pay What Investors Capture after Execution and Costs (Ajay Kumar Verma, Shravya Barkam, 2026). https://arxiv.org/abs/2612.49486
- Found by: arxiv (`arxiv:2612.49486#bitcoin-versus-altcoin-pairs`); text used: full text (https://arxiv.org/html/2612.49486), read in memory, references and proofs removed (5,041 characters)
- One of several strategies in this paper: Bitcoin versus altcoin pairs: The same 60-day score rule (enter beyond 2, exit at zero, two-year return hedge) on nine pairs of Bitcoin against another large cryptocurrency of January 2018, such as ETH, XRP, BCH, ADA, LTC, XLM, NEO or EOS, with daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper applies its full pairs rule to nine pairs of Bitcoin against the other large coins of January 2018 and reports their trades and results, and the signal needs only daily crypto closes. The text does not name the nine coins, so the exact list is our reconstruction.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2); our own choice: The names of the nine coins, including DASH in place of IOTA
- Rule 2: found in the paper (Section 3.3); our own choice: Simple returns, intercept, and no trading when h is not positive or history is missing
- Rule 3: found in the paper (Section 3.3, after Equation (2)); our own choice: Sample standard deviation; calendar days for crypto
- Rule 4: found in the paper (Section 3.3); our own choice: One position per pair at a time
- Rule 5: found in the paper (Section 3.3)
- Rule 6: found in the paper (Appendix A.2)
- Rule 7: found in the paper (Table 8 note); our own choice: Applying the equal split to the nine coin pairs
- Rule 8: found in the paper (Section 3.2); our own choice: Requiring two full calendar years, which gives a 2020 start

## Notes from extraction to coding
Keep a state per pair (flat, long gap or short gap, plus the h of the signal day), or rebuild it deterministically by replaying daily from 2020-01-01. On the first day, a pair that is already beyond +/-2 enters.

For a flat pair use the h of the decision date's calendar year. For an open pair recompute the whole 60-day window and today's gap with the stored h.

Coin histories on Yahoo begin on 2017-11-09 for most of these coins, so the 2018-2019 window for the first hedge is complete.

Return 'no change' on days when no pair enters or exits. When any pair changes, return the full target vector: for each open pair, (1/9) x its entry weights, with BTC-USD netted across pairs.

Both the regression and the 60-day window use only days on which both coins have a price. If a coin has no current price (data gap or series ended), close that pair and do not open a new one until prices return and 60 prior observations exist.

Gross exposure is at most 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-altcoin-pairs-verma-2026 --match yes` (or `--match no --note "..."`)
