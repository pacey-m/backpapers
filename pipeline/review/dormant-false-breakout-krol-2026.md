# False-Breakout Fading of Dormant Levels (S&P 500, Gold, Oil) (`dormant-false-breakout-krol-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Steretic Logic as a Risk Filter for Trend-Following Trading Systems: Gains over Classical Rules and Limits of the Theory (Oleksandr Krol, 2026). https://doi.org/10.5281/zenodo.24969583
- Found by: openalex (`doi:10.5281/zenodo.24969583#false-breakout-fading-with-a-dormant-level-filter`); text used: full text (https://zenodo.org/records/24969584/files/sl_markets.pdf), read in memory, references and proofs removed (1,648 characters)
- One of several strategies in this paper: False-breakout fading with a dormant-level filter: When a new 20-day high closes back below the prior high (or the reverse for lows), go short (or long), but only if the broken extreme is at least 10 days old. The stop sits beyond the extreme, with a 2R target, decided daily on SPY, GLD and USO. This is a reversal signal; it lost money in the paper even with the filter.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests this rule (FC): fade a failed 20-day breakout when the broken extreme is at least 10 days old, with a stop beyond the extreme and a 2R target. It can be computed from daily high, low and close on ETFs holding three of the paper's five markets, with small choices for details the paper leaves open.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.63, annual return: -0.028, annual vol: None
- Where: Table 3, row FC (false breakout with dormant level), 2018–2026 columns, five instruments (BTC, ETH, gold, S&P 500, WTI) at 1% risk per trade, after costs. The 2000–2017 figures are Sharpe -0.30 and annual return -0.9%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Strategies); our own choice: Use of regular-hours highs and lows and exclusion of today from the 20-session window.
- Rule 2: found in the paper (Section 4, Strategies); our own choice: No trade when both signals occur on one day.
- Rule 3: found in the paper (Table 2, Dormant level row); our own choice: Using the most recent occurrence of a repeated extreme.
- Rule 4: found in the paper (Section 4, Strategies); our own choice: Fill at the next open and one position per ETF.
- Rule 5: found in the paper (Section 4, Strategies); our own choice: Stop at the signal day's extreme with no buffer.
- Rule 6: found in the paper (Section 4, Strategies)
- Rule 7: found in the paper (Section 4, Strategies); our own choice: Check frequency of 15 minutes and no time-based exit.
- Rule 8: found in the paper (Section 4, Costs and accounting); our own choice: Sizing from the signal-day close, the gross exposure cap and fixed weight until exit.

## Notes from extraction to coding
Use intraday mode with decision times every 15 minutes from 09:45 to 15:45 plus "close". Entries are decided only at "close", using today's complete regular-session high, low and close; no look-ahead.

Exit checks compare the latest 15-minute bar close with the stop and target (short: price >= stop or price <= target; long: the reverse).

R and the target use the engine's recorded entry price. The stop comes from the signal day's bar and must be stored, or recomputed from the bar of the session before the entry date.

If the entry fill at the open is already beyond the stop (R <= 0 in the trade's direction), exit at the first check.

Skip a signal if the distance from the close to the stop is zero or negative.

A position that exits can be replaced only by a signal found at that day's close or later.

Return "no change" when nothing is entered or exited. When one ETF changes, keep the others at their existing target weights.

The first decision needs 20 complete prior sessions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dormant-false-breakout-krol-2026 --match yes` (or `--match no --note "..."`)
