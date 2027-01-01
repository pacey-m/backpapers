# Ethereum 2/25-Day Moving Average Crossover, Five-Day Long or Short (`eth-ma-crossover-hudson-2021`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Technical trading and cryptocurrencies (Robert S. Hudson, Andrew Urquhart, 2021). https://doi.org/10.1007/s10479-019-03357-1
- Found by: openalex (`doi:10.1007/s10479-019-03357-1`); text used: full text (https://link.springer.com/content/pdf/10.1007/s10479-019-03357-1.pdf), read in memory, references and proofs removed (10,843 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states its best in-sample rule for each coin and tests it out of sample, and the Ethereum moving-average rule is given with all five parameters, so it can be copied exactly. The channel breakout behind the earlier entry cannot be decoded from the paper, and the Ripple rule depends on same-close execution that our Ripple data does not allow.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.19, annual return: None, annual vol: None
- Where: Table 9, p. 213, Ethereum, rule MA4 2/25/0/1/5, annualised Sharpe ratio over the authors' out-of-sample period (first six months of 2018), before transaction costs. The return in that table (0.0631) is left out because its units are unclear.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 9 note, p. 213); our own choice: Filling one minute after the close is how the engine executes.
- Rule 2: found in the paper (Table 9, p. 213 (Ethereum row); averages defined in Appendix, p. 215); our own choice: Reading the five numbers as p, q, x, d, k in the appendix's order.
- Rule 3: found in the paper (Appendix, MA4, p. 215); our own choice: Reading the signal as a crossing of the two averages; 100% of NAV as the size of a long position of 1.
- Rule 4: found in the paper (Appendix, MA4, p. 215); our own choice: Reading the signal as a crossing of the two averages.
- Rule 5: found in the paper (Section 4, p. 197); our own choice: The expected share of time out of the market is our own remark.
- Rule 6: found in the paper (Section 4, p. 197); our own choice: Reversing and restarting the count on an opposite signal within a holding window.

## Notes from extraction to coding
Use one bar per day and a single decision time, "close". Keep the function stateless. For each of the last 5 days s (t-4..t), compute MA2 and MA25 at s and s-1. An up signal is MA2[s] > MA25[s] and MA2[s-1] <= MA25[s-1]. A down signal is MA2[s] < MA25[s] and MA2[s-1] >= MA25[s-1]. The weight is +1 or -1 from the latest such s, else 0. At least 30 daily closes are needed; return 0 if fewer are available. Return the target weight every day, including 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review eth-ma-crossover-hudson-2021 --match yes` (or `--match no --note "..."`)
