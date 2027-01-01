# Broad-versus-Part Pairs Trading in Bond, Commodity and Currency ETFs (`broad-fund-pairs-bonds-commodities-fx-verma-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Cost of Waiting When Mean Reversion Fails to Pay What Investors Capture after Execution and Costs (Ajay Kumar Verma, Shravya Barkam, 2026). https://arxiv.org/abs/2612.49486
- Found by: arxiv (`arxiv:2612.49486#broad-bond-commodity-and-currency-fund-pairs`); text used: full text (https://arxiv.org/html/2612.49486), read in memory, references and proofs removed (5,041 characters)
- One of several strategies in this paper: Broad bond, commodity and currency fund pairs: The same rule on pairs of a broad non-equity fund and one of its parts (aggregate bonds against corporates or Treasuries, broad commodities against agriculture or energy, a currency basket against the euro), long-short with daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only daily adjusted closes of liquid US-listed funds and a T-bill yield that Yahoo carries. It trades bonds, commodities and currencies, so it is distinct in instruments from the equity, twin-fund and crypto entries from this paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2); our own choice: The specific tickers of the 20 pairs
- Rule 2: found in the paper (Table 2, Hedge); our own choice: Regression intercept, handling of non-positive slope and the minimum number of returns
- Rule 3: found in the paper (Section 3.3); our own choice: The T-bill series and accrual formula
- Rule 4: found in the paper (Section 3.3, after Equation (2)); our own choice: Sample standard deviation
- Rule 5: found in the paper (Section 3.3)
- Rule 6: found in the paper (Section 3.3); our own choice: Immediate reversal on an opposite signal
- Rule 7: found in the paper (Section 7.3, Table 8 note); our own choice: Applying the equal split to these 20 pairs
- Rule 8: our own choice: When target weights are resubmitted

## Notes from extraction to coding
State per pair is (side, h). Either replay the state machine from flat over the last 250 sessions of the window on each call, or carry it forward between calls if the engine allows it. In a replay, each signal day uses the h of its own calendar year, and an open trade keeps its entry h. The window holds about 700 sessions, so the Y-2 data may be partly cut off; use what is there, subject to the 120-return minimum.

Detect changes by comparing each pair's side after today with its side after the previous session. On the first call, return the current target weights.

Forward-fill ^IRX. C_t may start at 0 at the beginning of the 61-session score window, because a constant shift does not change z. Within the window it must accrue daily, using that trade's h.

Skip a pair on a date if either fund lacks 61 valid prices. AGZ and the other funds all have prices well before 2016. Returns for the regression are pairwise complete.

The gross exposure is at most 1.0 before netting.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review broad-fund-pairs-bonds-commodities-fx-verma-2026 --match yes` (or `--match no --note "..."`)
