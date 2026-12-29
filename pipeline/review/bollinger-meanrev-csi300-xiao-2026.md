# CSI 300 Bollinger Band and RSI Mean Reversion (ASHR) (`bollinger-meanrev-csi300-xiao-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Qualitative Comparison of Trend Following and Mean Reversion Strategy in CSI 300 Index under the View of Risk Adjusted Return in Different Market State (肖丽恒, 2026). https://doi.org/10.61173/fe11342
- Found by: openalex (`doi:10.61173/fe11342`); text used: full text (https://fe.deanfrancis.press/article/download/1218/1220), read in memory, references and proofs removed (1,955 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's best-performing strategy, a Bollinger Band plus RSI mean-reversion rule on the CSI 300, needs only daily closes and can be tested on a US-listed CSI 300 ETF. The paper gives no parameters or exit rule, so those are standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.816, annual return: 0.0655, annual vol: 0.0802
- Where: Table 1 (full-sample performance), Mean Reversion row, p. 5: Bollinger Band plus RSI strategy on the CSI 300 Index, January 2020 to June 2026, without transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1.1/1.3 (Introduction), p. 2); our own choice: ASHR as the proxy and deciding at each daily close
- Rule 2: found in the paper (Section 3.3, eq. (3), p. 3); our own choice: 20-day window, multiplier 2, population standard deviation
- Rule 3: found in the paper (Section 3.3, eq. (4), p. 3); our own choice: 14-session length and Wilder smoothing
- Rule 4: found in the paper (Section 3.3, p. 4); our own choice: RSI threshold of 30
- Rule 5: our own choice: Exit at the 20-day middle band, no stop or time limit
- Rule 6: our own choice: 100% long or cash, no short positions

## Notes from extraction to coding
Use a position-holding design: return 'no change' on days with no entry or exit signal, and derive the held state from the engine's current position. On an exit day return weight 0. Do not re-enter on the same day as an exit (the two conditions cannot both hold anyway). Wilder RSI: seed the averages with the simple mean of the first 14 daily changes in the available window, then update avg = (13*avg + x)/14 over the rest of the history passed in. Require at least 20 closes (and 15 for RSI) before any signal. If both average gain and average loss are zero, treat RSI as 50.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bollinger-meanrev-csi300-xiao-2026 --match yes` (or `--match no --note "..."`)
