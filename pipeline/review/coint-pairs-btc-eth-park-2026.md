# Bitcoin-Ether Cointegration Pairs Trading (`coint-pairs-btc-eth-park-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Statistical Arbitrage Strategies Using Cointegration Analysis in Cryptocurrency Markets (Taekyung Park, 2026). https://doi.org/10.30574/ijsra.2026.18.2.0283
- Found by: openalex (`doi:10.30574/ijsra.2026.18.2.0283`); text used: full text (https://ijsra.net/sites/default/files/fulltext_pdf/IJSRA-2026-0283.pdf), read in memory, references and proofs removed (2,923 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a complete pairs-trading rule (60-day z-score of a cointegrating spread, with entry, exit and stop levels) on large cryptocurrencies, and daily crypto closes are enough to compute it. The one gap, how the hedge ratio is estimated without looking ahead, is filled with an expanding-window version of the authors' own regression.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.45, annual return: 0.1634, annual vol: 0.0845
- Where: Table 6 (pp. 523-524), BTC-ETH pairs strategy, full sample January 2022 to October 2024; Table 8 shows the same figures at 0.05% cost per trade. The paper states a 4.5% risk-free rate, but the printed return and volatility do not reproduce the printed Sharpe ratio under that rate.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.5.1, p. 524)
- Rule 2: found in the paper (Section 3.5.1, p. 519); our own choice: Expanding estimation window re-estimated daily, and the 365-day minimum
- Rule 3: found in the paper (Section 3.6, item 1, p. 519); our own choice: Applying the current day's beta to all 60 spread values
- Rule 4: found in the paper (Section 3.6, item 2, p. 520); our own choice: Sample standard deviation
- Rule 5: found in the paper (Section 3.6, item 3, p. 520); our own choice: No entry beyond |z| = 3 and free re-entry after a stop
- Rule 6: found in the paper (Section 3.6, item 3, p. 520)
- Rule 7: found in the paper (Section 3.6, item 3, p. 520)
- Rule 8: found in the paper (Section 3.6, item 4, p. 520); our own choice: 20% limit read as total gross exposure of the pair (10% per leg)

## Notes from extraction to coding
Use only days where both BTC-USD and ETH-USD have a close, and require at least 365 of them. The history requirement is an expanding window, so pass all history to the function and declare a minimum of 365 days.

Take the current state from the held position (the sign of the BTC position: positive = long spread, negative = short spread). Return 'no change' while a position is held and neither the exit nor the stop applies, and also when flat with no entry signal.

Order of checks each day: first the exit and stop for an open position, then the entry test. If a long spread is closed because z jumped to between +2 and +3, open the short spread the same day (and the mirror case). A stop leaves |z| > 3, so nothing is opened that day.

The entry bounds are strict at 2.0 and inclusive at 3.0 (2 < |z| <= 3). If the 60-day standard deviation is zero or not finite, make no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review coint-pairs-btc-eth-park-2026 --match yes` (or `--match no --note "..."`)
