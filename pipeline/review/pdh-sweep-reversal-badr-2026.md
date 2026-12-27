# Previous-Day High/Low Sweep Reversal (Intraday, SPY and QQQ) (`pdh-sweep-reversal-badr-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Do Profitable Backtests Survive? Evidence from 325 Futures Strategy Variants Across Ten Markets (Khaled Badr, 2026). https://doi.org/10.5281/zenodo.25633414
- Found by: openalex (`doi:10.5281/zenodo.25633414#previous-day-high-low-sweep-reversal`); text used: open-access PDF (https://zenodo.org/records/25633415/files/do-profitable-backtests-survive.pdf), read in memory, references and proofs removed (3,019 characters)
- One of several strategies in this paper: Previous-day high/low sweep reversal: On QQQ and SPY with 15-minute bars, go short when price trades above the previous session's high and then closes a bar back below it, and go long for the mirror case at the previous low. Positions have a stop beyond the day's extreme and are closed by the end of the day.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The sweep-and-reclaim signal needs only intraday prices of SPY and QQQ, which the intraday engine supplies. The paper does not disclose its entry or exit logic, so the details are our own assumptions and the test is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep the strategy stateless: at every decision time, replay the current session's completed 15-minute bars for each ETF to find the first signal bar, its direction, the stop level (session extreme through the signal bar) and whether any later bar has breached it. The target follows from that replay. Comparisons are strict (high > PDH, close < PDH, low < PDL, close > PDL; stop breached only if strictly beyond).

If neither ETF's target differs from what it was at the previous decision time, return 'no change' to avoid small rebalancing trades. At 'close-1' return 0 for both; the unfinished last bar is not used.

On early-close days, ignore scheduled times at or after the close, and allow no new entry at or after 'close-1'. Take PDH and PDL from whatever bars the previous session had, including a half day. If the latest bar for an ETF is missing, leave its state as derived from the available bars.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pdh-sweep-reversal-badr-2026 --match yes` (or `--match no --note "..."`)
