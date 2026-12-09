# BTC Bollinger-Keltner Squeeze Breakout with ATR Exits (`btc-squeeze-breakout-zeko-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Building the Bar Before the Model: A Pre-Registered Evaluation of a Retail Crypto Strategy (Vincent Zeko, 2026). https://doi.org/10.5281/zenodo.24807842
- Found by: openalex (`doi:10.5281/zenodo.24807842`); text used: open-access PDF (https://zenodo.org/records/24807843/files/Building%20the%20Bar%20Before%20the%20Model%20A%20Pre-Registered%20Evaluation%20of%20a%20Retail%20Crypto%20Strategy.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly about audit methodology and reports a null result, but it does describe a concrete long-only BTC strategy: a Bollinger/Keltner squeeze breakout on 4-hour bars with a two-day confirmation and ATR stop and target. That can be approximated with intraday BTC-USD bars. The score formula is not given, so the entry rule is our own explicit reconstruction.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build 4-hour bars from 60-minute bars and keep enough history for 120 + 20 bars of warm-up (about 25 days). Persist state across calls: the buy-state result at each 24:00 evaluation, the bar index or time of the last release event, the last exit time, the entry price and ATR14 at entry. Use the actual fill price (engine entry price) as the entry price. Compute the bandwidth percentile rank as the fraction of the last 120 bandwidth values that are ≤ the value being ranked. At non-24:00 decision times, return 'no change' unless an exit fires. If a stop and target could both trigger, only one can, because the check uses a single close. ATR uses a simple average of true range (not Wilder smoothing).

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 1440 60Min bars needs 696 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-squeeze-breakout-zeko-2026 --match yes` (or `--match no --note "..."`)
