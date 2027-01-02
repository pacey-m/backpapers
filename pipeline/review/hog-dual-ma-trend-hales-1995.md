# Hog Futures Dual Moving Average Trend Rule (`hog-dual-ma-trend-hales-1995`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Technical Analysis and Market Efficiency in the Live Hog Futures Market (John William Hales, Marvin L. Hayenga, 1995). https://doi.org/10.22004/ag.econ.285651
- Found by: openalex (`doi:10.22004/ag.econ.285651#dual-moving-average-crossover-on-hog-futures`); text used: full text (https://ageconsearch.umn.edu/record/285651/files/confp4-95.pdf), read in memory
- One of several strategies in this paper: Dual moving average crossover on hog futures: Daily trend rule on lean hog futures (HE=F): long or short according to whether a shorter moving average is above or below a longer one, combined with a stop loss. The authors report that it did not perform well, and the available text gives no average lengths or stop levels.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors test a dual moving average trend rule with stop losses on hog futures, and it can be run on CME lean hog futures. The available text omits the average lengths and stop levels, so those are our choices and the copy is loose. It is a trend signal, distinct from the overbought/oversold RSI entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Introduction, p. 12); our own choice: Lean hog front contract as successor to live hogs; daily closes.
- Rule 2: found in the paper (Introduction, p. 12); our own choice: The 5 and 20 session lengths and simple averaging.
- Rule 3: found in the paper (Introduction, p. 12); our own choice: Long/short at 100% notional on crossovers only, tie handling, and cash before the first turn.
- Rule 4: found in the paper (Introduction, p. 13); our own choice: The 5% stop level and checking it on daily closes.
- Rule 5: our own choice: Staying in cash after a stop until the next crossover.

## Notes from extraction to coding
Compute the trend state (+1 or -1) over the whole available HE=F history, forward-filling exact ties. A turn is a session whose state differs from the previous session's state; the first session with a defined 20-day average is not a turn. Check for a turn first: if today is a turn, return the new signed weight, even if a stop would also have triggered. Otherwise, if a position is open and the stop condition holds against the engine's entry price, return weight 0. Otherwise return no change. Use only price ratios for the stop, since the series is back-adjusted. The 20-session warm-up is short, so the backtest can start at the normal date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hog-dual-ma-trend-hales-1995 --match yes` (or `--match no --note "..."`)
