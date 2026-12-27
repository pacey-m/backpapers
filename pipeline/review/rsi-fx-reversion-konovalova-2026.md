# RSI Mean Reversion on Major Currency Pairs (`rsi-fx-reversion-konovalova-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: EVALUATING THE EFFECTIVENESS OF SPECULATIVE STRATEGIES USED BY RETAIL INVESTORS IN THE FOREX MARKET (М.Е. Коновалова, О.Ю. Кузьмина, Н. Н. Лоторева, М. С. Кшнякина, Е.В. Слесаренко, 2026). https://doi.org/10.26730/2587-5574-2026-4-66-75
- Found by: openalex (`doi:10.26730/2587-5574-2026-4-66-75#rsi-mean-reversion-on-major-currency-pairs`); text used: abstract only (no open full text)
- One of several strategies in this paper: RSI mean reversion on major currency pairs: On EUR_USD, GBP_USD, USD_JPY, USD_CHF, AUD_USD, USD_CAD and NZD_USD, buy a pair when its 14-day RSI falls below 30 and sell it short when RSI rises above 70, exiting when RSI returns to 50. Checked daily with equal weight per pair.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A daily RSI overbought/oversold rule on seven major currency pairs needs only daily exchange rates, which the engine supports. Only the abstract is available, so the parameters are standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the RSI over the whole price window supplied (up to about 700 sessions), so the Wilder seed has no practical effect. Drop missing closes per pair before taking differences; if a pair has fewer than 15 valid closes, or no price on the decision date, keep its current state. Determine each pair's state from the sign of the currently held position, not from a replay of history. On the first decision all pairs are flat and can enter if the RSI is beyond a threshold that day; if none is, returning zero weights or 'no change' is equivalent. A long can flip directly to a short (and the reverse) if the RSI jumps across both levels in one day. Entry thresholds are strict (<30, >70); exits are inclusive (>=50, <=50).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-fx-reversion-konovalova-2026 --match yes` (or `--match no --note "..."`)
