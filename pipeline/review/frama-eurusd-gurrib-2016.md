# Fractal Adaptive Moving Average Crossover on EUR/USD (`frama-eurusd-gurrib-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Optimizing the Performance of the Fractal Adaptive Moving Average Strategy: The Case of EUR/USD (Ikhlaas Gurrib, Elgilani Eltahir Elshareif, 2016). https://doi.org/10.5539/ijef.v8n2p171
- Found by: openalex (`doi:10.5539/ijef.v8n2p171`); text used: full text (https://www.ccsenet.org/journal/index.php/ijef/article/download/54265/30307), read in memory, references and proofs removed (4,800 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a clear long/short rule: a daily price crossover of a 131-day fractal adaptive moving average on EUR/USD. The CME Euro FX future holds the same exposure and has the daily highs and lows the indicator needs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.781, annual return: 0.2453, annual vol: 0.1132
- Where: Section 4 text, p. 176-177, EUR/USD daily 2000-2015. The Sharpe ratio is the one stated for the 125-day FRAMA, as none is stated for the 131-day version; annual return and volatility are for the 131-day version. The Sharpe ratio uses a 4.42% risk-free rate.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Research Findings); our own choice: Using the CME Euro FX future in place of spot EUR/USD.
- Rule 2: found in the paper (Section 5, Conclusive Remarks; formula in Section 2); our own choice: Splitting the odd 131-session window into 65 and 66 sessions.
- Rule 3: found in the paper (Section 2, below equation (2)); our own choice: Explicit clipping of alpha to 0.01-1.
- Rule 4: found in the paper (Section 2, below equation (2)); our own choice: Starting the recursion at the first session with a full 131-session window.
- Rule 5: found in the paper (Section 4, trading rule before Table 1); our own choice: Position size of 100% notional.
- Rule 6: found in the paper (Section 4, trading rule before Table 1); our own choice: Position size of 100% notional.
- Rule 7: found in the paper (Section 4, trading rule before Table 1); our own choice: No position before the first signal.

## Notes from extraction to coding
Recompute the FRAMA path from the start of the available 6E=F history up to the decision date on each call (or cache it causally); no future data. Use rows where high, low and close are all present. If HL12 or HL1+HL2 is zero or not finite, carry the previous alpha (use 0.01 if there is none). Comparisons are strict: equality on either day gives no new signal. The first FRAMA value equals the close, so no signal can occur on that day. Return the current side (+1, -1 or 0) as the target weight each day. Prices are back-adjusted, so use them only for ranges and the crossover comparison.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review frama-eurusd-gurrib-2016 --match yes` (or `--match no --note "..."`)
