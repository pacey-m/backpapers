# Annually Rebalanced 75/25 Stock and Short Treasury ETF Portfolio (`etf-rebalancing-vashakmadze-2012`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: ETF Portfolio Rebalancing for Retail Investors (Teimuraz Vashakmadze, 2012). https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID2019056_code1209381.pdf?abstractid=2018178&mirid=1&type=2
- Found by: openalex (`title:etf portfolio rebalancing for retail investors`); text used: full text (http://scholararticles.net/wp-content/uploads/2015/03/13_13_22p_Vashakmadze.pdf), read in memory, references and proofs removed (3,492 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a fixed-weight SPY/SHY portfolio rebalanced on a calendar schedule and reports its results, and both ETFs are available. It is a pure allocation scheme with no trading signal, but it can be copied directly.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.35, annual return: 0.0573, annual vol: 0.1104
- Where: Table 1, p. 17: 75% equities / 25% bonds, rebalanced annually, 12/31/2002 to 12/31/2011, before transaction costs. The Sharpe ratio is in excess of the 3-month US Treasury rate.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Research methodology, item 1a, p. 16)
- Rule 2: found in the paper (Types of portfolio rebalancing strategies, p. 14); our own choice: Buying the target mix at the first decision date of our backtest.
- Rule 3: found in the paper (Types of portfolio rebalancing strategies, Periodic Rebalancing, p. 14); our own choice: The last session of December as the annual rebalancing date.
- Rule 4: found in the paper (Introduction, p. 13)

## Notes from extraction to coding
Universe is SPY and SHY. The function is called at month-ends. Return {SPY: 0.75, SHY: 0.25} only when no position is held yet (first call) or when the decision date is in December (the month-end call in December is the last session of the year). On all other calls return the engine's 'no change' signal. Do not return the target weights every month, as that would turn the strategy into monthly rebalancing. No lookback or warm-up is needed. If the engine cannot return 'no change' with monthly calls, use daily calls and reproduce the same trade dates.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review etf-rebalancing-vashakmadze-2012 --match yes` (or `--match no --note "..."`)
