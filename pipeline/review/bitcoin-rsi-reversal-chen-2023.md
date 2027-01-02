# Bitcoin 14-Day RSI Overbought/Oversold Reversal (86/32) (`bitcoin-rsi-reversal-chen-2023`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Testing the Applicability of the Technical Trading Strategy in the Cryptocurrency Market (Anzhi Chen, Zigan Wang, Mengxin Yang, 2023). https://doi.org/10.12691/jfe-11-4-2
- Found by: openalex (`doi:10.12691/jfe-11-4-2#bitcoin-rsi-overbought-oversold-reversal-14-86-32`); text used: full text (https://pubs.sciepub.com/jfe/11/4/2/jfe-11-4-2.pdf), read in memory, references and proofs removed (2,522 characters)
- One of several strategies in this paper: Bitcoin RSI overbought/oversold reversal (14, 86, 32): Daily, BTC only, long or cash: buy when the 14-day RSI climbs back above 32 after being below it, and exit when it falls back below 86 after being above it.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states an RSI zone-exit rule, reports it on Bitcoin with parameters (14, 86, 32), and it needs only daily closes. It is an oscillator reversal signal, distinct from the moving-average crossover already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.774, annual return: 0.66816, annual vol: None
- Where: Table 4, p. 208, column 1: rsi(14, 86, 32) on BTC/USDT, in-sample August 2017 to 20 December 2021. The same table gives an out-of-sample (to October 2023) Sharpe ratio of 1.006 and annualised return of 19.367%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7, p. 204); our own choice: BTC-USD as the price source and execution at the next day's close
- Rule 2: found in the paper (Section 4.2, p. 200); our own choice: RSI set to 50 when there is no price change in the window
- Rule 3: found in the paper (Section 4.2, p. 200); our own choice: one day in the zone is enough; handling of exact ties at 32
- Rule 4: found in the paper (Section 4.2, p. 200); our own choice: one day in the zone is enough; handling of exact ties at 86
- Rule 5: found in the paper (Section 7, p. 204); our own choice: full weight when long, and the starting position taken from the latest signal in the history

## Notes from extraction to coding
Use an expanding window (all history given). Compute the daily changes, then rolling 14-change sums of gains and losses, so the first RSI needs 15 closes. Mark buy days (rsi[t-1] <= 32 and rsi[t] > 32) and exit days (rsi[t-1] >= 86 and rsi[t] < 86); the two cannot fall on the same day. The target weight is 1.0 if the latest marked day is a buy, otherwise 0.0. This stateless form is equivalent to holding between signals; returning 'no change' on days without a signal is also fine, as long as the first decision picks up the state from earlier history. Skip NaN RSI values at the start.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bitcoin-rsi-reversal-chen-2023 --match yes` (or `--match no --note "..."`)
