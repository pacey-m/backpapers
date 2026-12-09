# Beta-Adjusted Volume Propulsion on Hourly Bars (`volume-propulsion-hourly-khoong-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Novel Physics-Inspired Trading Signals from OHLCV Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume Propulsion (Wei Hao Khoong, 2026). https://arxiv.org/abs/2612.08094
- Found by: arxiv (`arxiv:2612.08094#volume-propulsion-beta-adjusted-candle-volume-thrust`); text used: arXiv HTML (https://arxiv.org/html/2612.08094)
- One of several strategies in this paper: Volume Propulsion (beta-adjusted candle-volume thrust): Long-only intraday rule on stocks using SPY as the benchmark. Thrust = candle location (close-open)/(high-low) times log(1+min(relative volume, 5)); its N-bar standardized mean minus beta times normalized SPY drift must reach g_in, together with an up bar. Exit when the net score falls to g_out or below, on a down bar, or at the maximum hold (baseline N=20, g_in=0.75, g_out=0, hold 60 bars).
- Model: claude-opus-5-5
- Decision: replicate. Volume Propulsion needs only hourly OHLCV bars for US stocks and SPY, which the intraday engine provides from 2016. Its volume-weighted candle-thrust signal, net of the market, differs from the other Khoong entries (acceleration, critical slowing, oscillator well), so it adds a distinct signal family.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep per-stock state: in position (bool), entry fill price, and the number of completed bars since entry. The hold counter starts at 0 at the entry fill and increments at each subsequent decision time; exit when it reaches 60. At the first decisions, while fewer than about 61 prior bars exist, no entries are possible. Use sample standard deviation (ddof=1) everywhere. Align SPY to each stock by timestamp; if a stock's bar or SPY's bar is missing at t, treat G_t as undefined. The U_t = 0 exit applies even when G_t is undefined. The return of the first bar of a session is measured from the previous session's last close (overnight gap included), as the formulas use consecutive bars. Return 'no change' when no stock changes state.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review volume-propulsion-hourly-khoong-2026 --match yes` (or `--match no --note "..."`)
