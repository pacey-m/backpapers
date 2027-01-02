# Previous-Day High/Low Breakout in Crude Oil Futures (`prevday-breakout-tan-2010`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Key to Trading Profits – Matching the Probability Distribution of a Contract with an Appropriate Mechanical Trading Strategy (Gary Tan, 2010). https://doi.org/10.5539/ijef.v2n2p3
- Found by: openalex (`doi:10.5539/ijef.v2n2p3`); text used: full text (https://ccsenet.org/journal/index.php/ijef/article/download/3851/4670), read in memory, references and proofs removed (2,698 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a stop-and-reverse breakout of the previous day's high and low on WTI crude oil futures, and the signal can be computed from daily CL=F highs and lows. The fills cannot be copied, because the paper trades inside the day at the breakout price and we can only trade at the next close, so it is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Mechanical Trading Model, p. 6)
- Rule 2: found in the paper (Section 3, p. 6 (equation 6))
- Rule 3: found in the paper (Section 3, p. 6 (equation 7 and following discussion))
- Rule 4: our own choice: Leaving the position unchanged when both the previous high and low are broken in one session
- Rule 5: found in the paper (Section 3, p. 6)
- Rule 6: found in the paper (Section 3, p. 6); our own choice: Sizing the single contract as 100% of NAV
- Rule 7: found in the paper (Section 3, p. 6); our own choice: Filling at the next session's close instead of at the breakout price
- Rule 8: our own choice: How the position is set on the first backtest date

## Notes from extraction to coding
Use the High and Low of CL=F. For each session t, buy = H[t] > H[t-1]*(1+1e-9) and sell = L[t] < L[t-1]*(1-1e-9). The signal is +1 if only buy, -1 if only sell, and undefined if both or neither. Skip pairs where any of the four values is missing. The desired side is the last defined signal up to and including the decision date (forward fill), which also gives the initial side. If the desired side equals the sign of the current position, return 'no change'; otherwise return weight +1.0 or -1.0 for CL=F.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review prevday-breakout-tan-2010 --match yes` (or `--match no --note "..."`)
