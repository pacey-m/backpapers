# 200-Day Moving Average Equity-or-Cash Switch (`spy-sma200-cash-switch-starling-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Six-Factor Residual Attribution, Purged Walk-Forward Validation & Volatility-Parity Risk Governance (Starling Quantitative Research, 2026). https://doi.org/10.5281/zenodo.24222815
- Found by: openalex (`doi:10.5281/zenodo.24222815#sma-200-binary-cash-switch`); text used: full text (https://zenodo.org/records/24222816/files/RN-03-Six-Factor-Residual-Attribution-Starling-Quantitative.pdf), read in memory
- One of several strategies in this paper: SMA-200 binary cash switch: Hold SPY while its close is above its 200-day simple moving average and move fully to cash otherwise, checked daily. The paper uses this rule as a whipsaw-prone comparison for its portable-alpha core.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper does include a 200-day moving-average rule that switches fully between equities and cash, reported as a comparison for its portable-alpha core. It can be run on daily SPY closes, although the paper gives few details about it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 05, p. 5); our own choice: SPY as the series, simple average of daily adjusted closes including the current one
- Rule 2: found in the paper (Section 05, p. 5); our own choice: Above-average means invested, strict inequality with ties going to cash, weight of 1.0
- Rule 3: our own choice: Daily checking, no band, delay or minimum holding period, and the estimate of time out of the market

## Notes from extraction to coding
Return a target on every daily call: {SPY: 1.0} if close > mean of the last 200 closes, else {SPY: 0.0}. If fewer than 200 closes are available, hold cash. The signal warm-up before 2018 covers the lookback.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review spy-sma200-cash-switch-starling-2026 --match yes` (or `--match no --note "..."`)
