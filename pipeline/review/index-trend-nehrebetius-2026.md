# Nova Arc: Weekly Trend Following on US Equity Index Futures (`index-trend-nehrebetius-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: RiskAnalysisVector: a trade-filtering layer for rule-based crypto and FX strategies — a 12-month own-account study (Dom Inwestycyjny Nehrebetius S.A., 2026). https://doi.org/10.5281/zenodo.24573856
- Found by: openalex (`doi:10.5281/zenodo.24573856#nova-arc-equity-index-trend-following`); text used: full text (https://zenodo.org/records/24575385/files/report.pdf), read in memory, references and proofs removed (1,807 characters)
- One of several strategies in this paper: Nova Arc equity index trend following: Weekly trend following on equity index futures (ES=F, NQ=F, RTY=F, YM=F) using 1-, 3- and 12-month momentum, a 200-day moving-average filter, a stop of 3x weekly ATR, no leverage, a relative-strength growth/value tilt and a partial short hedge when several indices break trend together.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states Nova Arc's signal (1-, 3- and 12-month momentum, a 200-day average filter, a 3x weekly ATR stop, weekly rebalancing, a growth/value tilt and a short hedge) and reports its results, so it can be built on US equity index futures. Confidence is low because the way these parts combine, the tilt, the hedge size and trigger, and the markets traded are largely not stated.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.976, annual vol: 0.273
- Where: Table 1, Nova Arc: own-account live results for 2025-12-01 to 2026-11-26, before the profit-share fee (net 92.7%), including the unpublished ML filter and not independently verified. Section 5.3 puts its average monthly P&L at 4.62 times the S&P 500's average monthly move, which is hard to reconcile with the stated no-leverage rule.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1, Nova Arc); our own choice: The four specific futures; trading at the next session's close.
- Rule 2: found in the paper (Section 5.1, Nova Arc); our own choice: Counting positive horizons; 21, 63 and 252 sessions.
- Rule 3: found in the paper (Section 5.1, Nova Arc); our own choice: Simple average; weight proportional to the score.
- Rule 4: found in the paper (Section 5.1, Nova Arc); our own choice: NQ=F and YM=F as proxies, the strength measure and the slice sizes.
- Rule 5: found in the paper (Section 5.1, Nova Arc); our own choice: Equal base slices adding to 100%.
- Rule 6: found in the paper (Section 5.1, Nova Arc); our own choice: 14-week ATR, fixed stop from entry, weekly checking and re-entry.
- Rule 7: found in the paper (Section 5.1, Nova Arc); our own choice: Two of four indices, half the long exposure, ES=F as the hedge.

## Notes from extraction to coding
Ask for all available history. The engine's position entry price is unreliable for this rule because ES=F nets the long leg against the hedge, so rebuild the long-leg state on each call by replaying the weekly decisions (last session of each ISO week in the data, the current date included). Start the replay at the first week where all four markets have at least 253 daily closes and 15 weekly bars, with all legs flat.

Per week and per index:
1. eligible = close > SMA200 (including today's close) and score >= 1.
2. If the leg is on and close <= entry_close * (1 - 3 * entry_atr_frac), turn it off and do not reopen it that week.
3. Else if the leg is on and not eligible, turn it off.
4. Else if the leg is off and eligible, turn it on and record entry_close and entry_atr_frac.

A leg that stays on keeps its original entry values, while its weight is recomputed each week from the current score and base slice.

True range of a week = max(H-L, |H-prevC|, |L-prevC|) using the weekly high, low and previous weekly close. Divide by prevC and average the last 14 weeks, including the current one. Holiday-shortened weeks count as normal weeks.

Hedge = 0.5 * sum of the four long weights if at least 2 closes are below their SMA200, else 0. Final ES weight = ES long weight - hedge; it may be negative. Gross exposure stays at or below 1.5.

RTY=F history on CME may begin only in mid-2017, in which case the backtest starts about a year later. That is acceptable.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review index-trend-nehrebetius-2026 --match yes` (or `--match no --note "..."`)
