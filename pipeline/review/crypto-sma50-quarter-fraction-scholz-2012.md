# Long-or-Cash SMA Timing with a 25% Fixed Fraction on Bitcoin and Ether (`crypto-sma50-quarter-fraction-scholz-2012`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Size matters! How position sizing determines risk and return of technical timing strategies (Peter Scholz, 2012). https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf
- Found by: openalex (`title:size matters how position sizing determines risk and return of technical timing strategies#crypto-sma-long-short-with-small-fixed-fraction`); text used: full text (https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf), read in memory, references and proofs removed (6,800 characters)
- One of several strategies in this paper: Crypto SMA long/short with small fixed fraction: Long or short BTC-USD and ETH-USD against their 50-day SMA, with a fixed fraction of 0.25 of NAV per coin, rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's moving-average timing rule with a small fixed position fraction needs only daily closes, so it can be applied unchanged to BTC and ETH. The authors forbid short positions, so their version is long or cash, not long/short.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.2075, annual return: 0.0101, annual vol: 0.0489
- Where: Table 4, p. 29 (f-25%, SMA 5, middle drift row 0.086, volatility 26%). These are averages over simulated random-walk paths calibrated to equity indices, not a crypto backtest.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The choice of BTC-USD and ETH-USD and the equal split into two accounts.
- Rule 2: found in the paper (Section III.2, p. 5); our own choice: d = 5, the first of the intervals the paper tests.
- Rule 3: found in the paper (Section III.2, p. 5)
- Rule 4: found in the paper (Section III.3, p. 6); our own choice: 25% among the tested fractions.
- Rule 5: found in the paper (Section III.3, p. 6)
- Rule 6: found in the paper (Section III.3, p. 6)

## Notes from extraction to coding
The signal needs 6 closes (today plus the 5 before it). On the first decision, open a 12.5% position in every coin whose signal is long. Return 'no change' when no coin's long/cash state differs from what is held. When one coin changes and the other is held, keep the held coin at its current weight if the engine exposes it. Otherwise estimate it as 0.125*g / (1 + 0.125*(g - 1)), where g is today's close divided by its entry price. Do not reset a held coin to 0.125. If a coin has a missing close, leave its state unchanged.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-sma50-quarter-fraction-scholz-2012 --match yes` (or `--match no --note "..."`)
