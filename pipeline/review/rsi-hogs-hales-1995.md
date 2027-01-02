# RSI Overbought/Oversold Rule on Hog Futures (`rsi-hogs-hales-1995`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Technical Analysis and Market Efficiency in the Live Hog Futures Market (John William Hales, Marvin L. Hayenga, 1995). https://doi.org/10.22004/ag.econ.285651
- Found by: openalex (`doi:10.22004/ag.econ.285651`); text used: full text (https://ageconsearch.umn.edu/record/285651/files/confp4-95.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors test RSI trading rules with stop losses on CME hog futures and report them as profitable, and lean hog futures give us the same market with a computable signal. The available text stops before the methodology, so the lookback, thresholds, stop level and rule direction are our assumptions and the copy is loose.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract, first page); our own choice: Lean hog front contract as the successor market and daily evaluation at the close.
- Rule 2: found in the paper (Introduction); our own choice: 14-session length, Wilder smoothing and use of percentage returns.
- Rule 3: found in the paper (Introduction); our own choice: Thresholds of 30 and 70, crossing trigger, stop-and-reverse exit and choice of the oscillator over the trend version.
- Rule 4: found in the paper (Abstract, first page); our own choice: 5% stop level, close-based check and waiting for a new signal after a stop.
- Rule 5: our own choice: Position size of 100% of NAV long or short, and flat before the first signal.

## Notes from extraction to coding
Compute returns as close[t]/close[t-1]-1 and run the Wilder recursion over all history available up to the decision date; do not use price differences of the back-adjusted levels. Do not reconstruct a position from before the first decision date: start flat and wait for a new crossing. On each date check for a new signal first: an opposite signal reverses the position even if the stop is also hit. A same-direction signal while holding keeps the position and the original entry price. Otherwise, if the stop is hit, set the weight to 0. Otherwise return 'no change'. The stop compares today's close with the engine's entry price of the current position; a reversal sets a new entry price. After a stop no extra state is needed, because only a fresh crossing opens a new position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-hogs-hales-1995 --match yes` (or `--match no --note "..."`)
