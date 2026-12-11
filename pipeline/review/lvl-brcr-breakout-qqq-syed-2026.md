# Lvl BRCR: Breakouts Through Key Daily Levels on 15-Minute QQQ Bars (`lvl-brcr-breakout-qqq-syed-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Lvl BRCR: Breakout, Retest, Continuation and Rejection at Key Daily Levels - An Original Intraday Strategy and Indicator: Definition and Multi-Timeframe Evaluation on NAS100 (Abdul Rasheed Syed, 2026). https://doi.org/10.5281/zenodo.24500635
- Found by: openalex (`doi:10.5281/zenodo.24500635`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The breakout setup at key daily levels (previous days' highs and lows, the daily open and the weekly opening gap) needs only intraday OHLC bars. These are available for QQQ, a proxy for NAS100, through the engine's intraday mode. Only the abstract is available, so the candle, stop and target details are assumptions and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Daily levels must come from the regular-session bars of the prior sessions. At the very start, wait until three completed sessions exist. Week boundaries: the first session of a new ISO week defines WO (its 09:30 open); WC is the last close of the prior week's final session. On days other than a week's first session, the WO and WC of the current week remain valid levels. DO is known only after the 09:30-09:45 bar's open, so it can be crossed by that first bar (its open equals DO, so a strict inequality excludes it on the first bar). Track position state (direction, entry, stop, targets, remaining fraction) inside the strategy, so that the weights returned are ±1, ±2/3, ±1/3 or 0. Return 'no change' when nothing happens. Use strict inequalities for crossing and the >= / <= convention stated in the rules for stops and targets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lvl-brcr-breakout-qqq-syed-2026 --match yes` (or `--match no --note "..."`)
