# Key Daily Level Sweep-and-Reject Fade on QQQ (15-minute) (`lvl-brcr-rejection-fade-qqq-syed-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Lvl BRCR: Breakout, Retest, Continuation and Rejection at Key Daily Levels - An Original Intraday Strategy and Indicator: Definition and Multi-Timeframe Evaluation on NAS100 (Abdul Rasheed Syed, 2026). https://doi.org/10.5281/zenodo.24500635
- Found by: openalex (`doi:10.5281/zenodo.24500635#key-level-rejection-fade`); text used: abstract only (no open full text)
- One of several strategies in this paper: Key-level rejection fade: On QQQ 15-minute bars, fade a sweep of a key daily level: go short when a bar's high goes above a level (prior-day/2-day/3-day high or low, daily open, weekly gap edge) but the bar closes back below it, and go long in the mirror case. The stop sits beyond the sweep extreme, targets are at the next levels in the reversal direction, and all positions are flat by the close.
- Model: claude-opus-5-5
- Decision: replicate. The rejection setup can be computed from QQQ intraday bars and daily highs, lows and opens. It is a fade (reversal) signal, the opposite of the main breakout entry on the same instrument, so its returns should differ. Only the abstract is available, so stop, target and sizing details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Derive daily OHLC from regular-hours 1-minute data (09:30-16:00) so levels match the bars traded. On Mondays (or the first session of a week) the weekly gap levels are the previous week's last close and today's open. On the first days of history, where fewer than three prior sessions exist, skip trading. Weekly levels require a prior week.

Merge levels within 0.01% to avoid duplicate targets. When the entry bar's stop is checked, start from the next bar, not the signal bar. If a single bar close hits several targets at once, take all of those thirds at that decision. If the stop and a target are both reached on the same close, they cannot both apply (they lie on opposite sides of entry), so no tie arises. After the break-even move, a close at or beyond the entry price exits the rest.

Weights after partial exits are ±2/3 and ±1/3. Return 'no change' when nothing happens.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lvl-brcr-rejection-fade-qqq-syed-2026 --match yes` (or `--match no --note "..."`)
