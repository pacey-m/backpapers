# S&P 500 Hourly Pivot-Price Crossover (`es-pivot-crossover-arnal-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Risks and Rewards of Trading Futures (Alexander F. Arnal, Ethan Andrew Patrick, 2015). https://digitalcommons.wpi.edu/mqp-all/1423
- Found by: openalex (`title:risks and rewards of trading futures#s-p-500-futures-pivot-point-price-crossover`); text used: full text (http://digital.wpi.edu/downloads/pn89d812k), read in memory, references and proofs removed (11,515 characters)
- One of several strategies in this paper: S&P 500 futures pivot-point price crossover: On hourly E-mini S&P 500 bars, trade long and short when the close crosses a pivot level computed as (high + low + 2 × open) / 4 over a period the paper does not report, with optimised stops and profit targets that are also not reported.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state a long and short crossover of the hourly close against a pivot level and report its results, and hourly SPY bars can stand in for their S&P 500 futures. The pivot window, stop and profit target are not reported, so this is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, S&P 500 strategy summary); our own choice: SPY instead of the future, regular-session bars, the bar boundaries and decision times
- Rule 2: found in the paper (Section 4, S&P 500 strategy summary); our own choice: The 6-bar window, excluding the current bar, and taking the open from the oldest bar
- Rule 3: found in the paper (Section 4, S&P 500 strategy summary); our own choice: The exact definition of a crossing between consecutive bars
- Rule 4: found in the paper (Section 5.1.3, Percent profitable); our own choice: Reversing from long to short on the opposite crossing
- Rule 5: found in the paper (Section 5.1.3, Net profit during the trading period); our own choice: 100% of NAV as the position size and holding until the opposite signal
- Rule 6: found in the paper (Section 4, S&P 500 strategy summary); our own choice: Leaving out the stop-loss and profit target

## Notes from extraction to coding
Use 60-minute bars anchored at 09:30, with the last bar 15:30-16:00. On early-close days there are fewer bars; the 6-bar window counts actual bars, whatever session they are in, and decision times after the early close do nothing. At each decision use only completed bars: with t the bar just ended, P_t uses bars t-6..t-1 and P_(t-1) uses bars t-7..t-2, so at least 8 bars of history are needed. If the feed's last bar is not yet complete at the 'close' decision, handle it so that the 15:30-16:00 bar is the one evaluated there. Return 'no change' when there is no crossover. A close exactly equal to P is not a signal. Do not re-issue the target weight on bars without a signal, so the position is not rebalanced every hour.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review es-pivot-crossover-arnal-2015 --match yes` (or `--match no --note "..."`)
