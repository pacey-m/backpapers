# Bollinger Band and RSI Mean Reversion on US Equity Index Futures (`bollinger-meanrev-us-index-futures-xiao-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Qualitative Comparison of Trend Following and Mean Reversion Strategy in CSI 300 Index under the View of Risk Adjusted Return in Different Market State (肖丽恒, 2026). https://doi.org/10.61173/fe11342
- Found by: openalex (`doi:10.61173/fe11342#bollinger-mean-reversion-on-equity-index-futures`); text used: full text (https://fe.deanfrancis.press/article/download/1218/1220), read in memory, references and proofs removed (1,955 characters)
- One of several strategies in this paper: Bollinger mean reversion on equity index futures: Apply the 20-day, 2-sigma Bollinger entry with an SMA20 exit, long and short, to ES=F, NQ=F, RTY=F and YM=F, equal weight, daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a mean-reversion rule (a close below the lower Bollinger Band confirmed by an oversold RSI, giving a buy signal) that can be applied unchanged to US equity index futures with daily prices. Its parameters and exit are not stated and are filled with standard values.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.816, annual return: 0.0655, annual vol: 0.0802
- Where: Table 1 (full-sample performance), Mean Reversion row: Bollinger Band and RSI strategy on the CSI 300 Index, January 2020 to June 2026, without transaction costs. It is not a result for US index futures.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: Markets (four US index futures) and equal 25% slices; the paper uses only the CSI 300 Index.
- Rule 2: found in the paper (Section 3.3); our own choice: 20-session window, 2 standard deviations, population standard deviation.
- Rule 3: found in the paper (Section 3.3, below equation 4); our own choice: 14-session period and Wilder's smoothing.
- Rule 4: found in the paper (Section 3.3); our own choice: RSI oversold threshold of 30; reading the rule as long only.
- Rule 5: our own choice: Exit at the 20-session moving average and keeping idle slices in cash.

## Notes from extraction to coding
Treat a slice as long if the current position in that market is non-zero. Return 'no change' on days when no market enters or exits; when any market changes state, return the full target vector (0.25 for each long market, 0 otherwise). Exit is checked only for markets already held, entry only for flat ones, so there is no same-day exit and re-entry. Compute the indicators from each market's available history (at least about 100 sessions for the RSI to settle is preferable; require at least 20 valid closes before any signal). RTY=F may have a shorter history than the others; keep it flat until it has enough data. Use the back-adjusted series for all indicators.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bollinger-meanrev-us-index-futures-xiao-2026 --match yes` (or `--match no --note "..."`)
