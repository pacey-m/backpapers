# Moving-Average Rule (1, 2 Days) on Cocoa Futures (`cocoa-technical-rules-boswijk-2001`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Success and failure of technical trading strategies in the cocoa futures market (H. Peter Boswijk, Gerwin A. W. Griffioen, Cars H. Hommes, 2001). http://papers.tinbergen.nl/01016.pdf
- Found by: openalex (`title:success and failure of technical trading strategies in the cocoa futures market`); text used: full text (https://pure.uva.nl/ws/files/1241714/95978_259fulltext.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests individual technical rules on daily New York (CSCE) cocoa futures, which CME cocoa futures can stand in for. No rule is presented as the main one, so the first in the authors' parameter grid is copied.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data); our own choice: Use of CJ=F as the stand-in for the CSCE contract
- Rule 2: found in the paper (Appendix, parameters of the moving-average rules); our own choice: Choosing this one rule, the first of the grid, out of the tested set
- Rule 3: found in the paper (Section 3, moving-average rules, position definition); our own choice: Flat before the first unequal pair
- Rule 4: found in the paper (Section 3, position in the market); our own choice: Notional equal to NAV and execution at the next session's close

## What a second reading of the paper found
Sent back for correction before the code was written.

- Holding-period and stop-loss rules count a signal only when the underlying position changes. For breakout rules, the paper makes every break of the local maximum or minimum a signal. Once flat after expiry or a stop, a new same-direction breakout (with band and delay applied) should re-enter, not wait for an opposite breakout. (the paper: "|hL} |i *LU@* 4?4@ E4@ 4@ @ ti** EM) t}?@*")

## Notes from extraction to coding
The signal is the sign of P(t) - P(t-1). When it is zero, carry forward the sign of the most recent nonzero daily change; if there is none, the weight is 0. Skip missing closes, so P(t-1) is the previous available close. Return the target weight (+1, -1 or 0) on every call.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cocoa-technical-rules-boswijk-2001 --match yes` (or `--match no --note "..."`)
