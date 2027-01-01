# 10/75-Day Moving Average Crossover on the Nifty 50 (`sma-crossover-nifty-yadav-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Do Simple Trading Rules Survive Out of Sample? Evidence On Backtest Overfitting and Trading Costs from Indian Equity Indices, With Lessons for No-Code Backtesting Platforms (Ayush Yadav, Bhojraj Shewale, 2026). https://doi.org/10.64388/ire1725814
- Found by: openalex (`doi:10.64388/ire1725814`); text used: full text (https://www.irejournals.com/formatedpaper/1725814.pdf), read in memory, references and proofs removed (3,654 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states its long-or-cash moving average crossover exactly and reports its returns, and the Nifty 50 half can be tested with INDY, an ETF on the same index, using the index itself for the signal. Nifty Bank has no usable instrument, so confidence is medium.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.89, annual return: 0.094, annual vol: 0.107
- Where: Table 2: Nifty 50 price index, SMA 10/75, full sample February 2012 to November 2026, cost 0.10% per side, zero risk-free rate, no interest on cash; annual return is CAGR.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.3, Table 1; Table 5); our own choice: Choosing the 10/75 pair, the authors' best in-sample Nifty 50 rule, as the main version among their crossovers.
- Rule 2: found in the paper (Section 3.3); our own choice: Treating equal averages as cash follows the word 'above'. The time out of the market is taken from the paper's figure for trend and crossover rules as a group.
- Rule 3: found in the paper (Section 3.4)

## Notes from extraction to coding
Compute the averages on the non-missing ^NSEI values only (drop NaN before taking the last 10 and 75). ^NSEI always has weight 0. With fewer than 75 index closes, hold cash. Equality of the two averages means cash. If INDY is already at the target, returning the same target or 'no change' are both fine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sma-crossover-nifty-yadav-2026 --match yes` (or `--match no --note "..."`)
