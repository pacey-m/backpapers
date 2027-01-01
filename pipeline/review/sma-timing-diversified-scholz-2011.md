# 5-Day Moving Average Timing on the S&P 500 (`sma-timing-diversified-scholz-2011`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The trend is not your friend! Why empirical timing success is determined by the underlying's price characteristics and market efficiency is irrelevant (Peter Scholz, Ursula Walther, 2011). https://www.econstor.eu/bitstream/10419/55525/1/665568843.pdf
- Found by: openalex (`title:the trend is not your friend why empirical timing success is determined by the underlying s price characteristics and market efficiency is irrelevant`); text used: full text (https://www.econstor.eu/bitstream/10419/55525/1/665568843.pdf), read in memory, references and proofs removed (8,593 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a long-or-cash simple moving average rule and tests it on real index data, including the S&P 500, and the rule needs only daily closes. It presents seven intervals with equal weight, so the first one it lists (5 days) is taken, not the 200 days of the earlier entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III.2, p. 9); our own choice: Holding SPY for the index, and trading only the US market of the 35.
- Rule 2: found in the paper (Section III.3, p. 10); our own choice: Choosing the 5-day interval from the seven tested.
- Rule 3: found in the paper (Section III.3, p. 10); our own choice: Position size of 100% of NAV; the paper trades one unit of the index.
- Rule 4: found in the paper (Section III.3, p. 10)
- Rule 5: found in the paper (Section III.3, p. 11); our own choice: Execution at the next session's close.

## Notes from extraction to coding
On each date, take the ^GSPC closes with NaNs dropped: today = the last value, average = mean of the five values before it (iloc[-6:-1]). If fewer than 6 values exist, stay in cash. Use >= for the buy signal. If the signal is long and SPY is already held, return 'no change' so there is no daily rebalancing; if it is long and nothing is held, set SPY = 1.0. If the signal is off, set SPY = 0. ^GSPC weight is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sma-timing-diversified-scholz-2011 --match yes` (or `--match no --note "..."`)
