# Soybean Crush Spread Reversion to the 5-Day Average (`crush-spread-mitchell-2010`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Soybean Futures Crush Spread Arbitrage: Trading Strategies and Market Efficiency (John B. Mitchell, 2010). https://doi.org/10.3390/jrfm3010063
- Found by: openalex (`doi:10.3390/jrfm3010063`); text used: full text (https://www.mdpi.com/1911-8074/3/1/63/pdf?version=1377702300), read in memory, references and proofs removed (2,828 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests a mean-reversion trade on the soybean crush spread using three futures markets we have; the dollar limits can only be approximated, so the copy is graded low. The second reader's figures are right (best per-trade risk-return at $380/$80, weak at $200/$0), but the author presents no setting as the main strategy and finds none profitable enough, so switching to $380/$80 would pick a version by its result and the rule stays at $200/$0.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction, eq. (1) and worked example, pp. 64-65); our own choice: Fixing contract dollar values at the worked example's prices
- Rule 2: found in the paper (Section 5, Methodology, p. 70); our own choice: Converting each leg's relative deviation to dollars with fixed contract values
- Rule 3: found in the paper (Section 5, Methodology, p. 69); our own choice: Choosing the $200 opening limit from the tested range
- Rule 4: found in the paper (Section 5, Methodology, pp. 69-70); our own choice: Choosing the $200 opening limit from the tested range
- Rule 5: found in the paper (Section 5, Methodology, p. 70); our own choice: Choosing the zero closing limit from the tested range
- Rule 6: found in the paper (Section 5, Methodology, p. 70); our own choice: Same-day switch into the opposite trade
- Rule 7: found in the paper (Section 1, Introduction, p. 65); our own choice: 100% gross notional and fixed-value weighting

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules use a $200 open and $0 close, where average profit is barely positive (coefficient of variation 30). The paper treats openings below 300 as unlikely opportunities and finds its best risk-return at 380/80. Use ±$380 to open; close a short when D < +80 and a long when D > -80. (the paper: "At opening limits of 380 and 400 the minimum shifts to a closing limit")

## Notes from extraction to coding
Compute x for each leg only from ratios of closes (A / close_t), so the signal does not depend on the back-adjustment level. Six sessions of history on all three legs are needed; if any of those closes is missing, make no change. Infer the open trade from the current position (meal weight positive = long spread, negative = short spread). Comparisons are strict: entry needs D > 200 or D < -200, exit needs D < 0 (short) or D > 0 (long). Start flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crush-spread-mitchell-2010 --match yes` (or `--match no --note "..."`)
