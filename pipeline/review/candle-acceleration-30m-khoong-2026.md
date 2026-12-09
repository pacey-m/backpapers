# Candle Acceleration: Volume-Weighted Candle Impulse on 30-Minute Bars (`candle-acceleration-30m-khoong-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Novel Physics-Inspired Trading Signals from OHLCV Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume Propulsion (Wei Hao Khoong, 2026). https://arxiv.org/abs/2612.08094
- Found by: arxiv (`arxiv:2612.08094#candle-acceleration`); text used: arXiv HTML (https://arxiv.org/html/2612.08094)
- One of several strategies in this paper: Candle Acceleration: One-bar intraday rule on stocks. Be long while the ratio of the previous bar's volume-weighted candle body to the absolute value of the bar before it is at least K (baseline 1) and positive, and the current bar closed up. Exit on any valid bar that fails these conditions.
- Model: claude-opus-5-5
- Decision: replicate. Candle Acceleration needs only intraday OHLCV bars of US stocks, which the intraday mode provides. Its signal is a lagged ratio of volume-weighted candle bodies, unlike the library's other Khoong entries (Critical Slowing, Oscillator Well, Volume Propulsion), and it runs on 30-minute bars rather than hourly ones.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build 30-minute bars from the 1-minute data: bars 09:30-10:00, ..., 15:30-16:00, 13 per regular session; half-day sessions simply have fewer bars. Indexing: at the decision time for bar t you need bars t, t-1 and t-2, chained across sessions; on the first bars of a session, t-1 and t-2 come from the previous session. The feature uses bars t-1 and t-2; the up-close test uses C_t versus C_{t-1}. Treat a zero volume or a zero body in bar t-2 (zero denominator) as undefined, which means no change. A zero body in bar t-1 gives a_t = 0, a valid feature that fails the entry test, so the slot exits. The stop-loss uses the engine's recorded entry price of the position. Return 'no change' for a stock only when its feature is undefined; otherwise return explicit targets of 1/6 or 0 per stock. Before enough bars exist, keep everything flat. META traded as FB before June 2022: use whatever symbol the engine maps to the continuous history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review candle-acceleration-30m-khoong-2026 --match yes` (or `--match no --note "..."`)
