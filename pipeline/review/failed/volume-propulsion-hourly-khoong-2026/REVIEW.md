# Volume Propulsion: Market-Adjusted Candle-Volume Thrust on 15-Minute Bars (`volume-propulsion-hourly-khoong-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Novel Physics-Inspired Trading Signals from OHLCV Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume Propulsion (Wei Hao Khoong, 2026). https://arxiv.org/abs/2612.08094
- Found by: arxiv (`arxiv:2612.08094#volume-propulsion-beta-adjusted-candle-volume-thrust`); text used: full text (https://arxiv.org/html/2612.08094), read in memory, references and proofs removed (3,551 characters)
- One of several strategies in this paper: Volume Propulsion (beta-adjusted candle-volume thrust): Long-only intraday rule on stocks using SPY as the benchmark. Thrust = candle location (close-open)/(high-low) times log(1+min(relative volume, 5)); its N-bar standardized mean minus beta times normalized SPY drift must reach g_in, together with an up bar. Exit when the net score falls to g_out or below, on a down bar, or at the maximum hold (baseline N=20, g_in=0.75, g_out=0, hold 60 bars).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper fully defines Volume Propulsion (features, entry, exit, parameter grid, walk-forward retuning) and reports its results on US stocks at intraday intervals. It can be rebuilt on 15-minute bars for six of the eight tickers, with SPY as the benchmark.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6.1, Sample and evaluation protocol); our own choice: Dropping NVDL and TSLL; using only the 15-minute interval.
- Rule 2: found in the paper (Section 4.6, Volume Propulsion); our own choice: Including the current bar in the thrust mean and standard deviation.
- Rule 3: found in the paper (Section 4.6, Volume Propulsion)
- Rule 4: found in the paper (Section 3.1, Bars and information timing); our own choice: How the maximum hold is counted; no re-entry on the same decision as an exit.
- Rule 5: found in the paper (Section 5.6, Costs, sizing, and risk controls)
- Rule 6: found in the paper (Section 5.5, Assets, benchmark, and options mode); our own choice: Combining the stocks in equal one-sixth slices.
- Rule 7: found in the paper (Section 5.3, Multi-pass walk-forward retuning); our own choice: The 2018-01-01 anchor for counting the 36-day blocks; the history beginning in 2016.
- Rule 8: found in the paper (Section 5.4, Objectives and reported metrics); our own choice: Tie-breaking between equal combinations; exhaustive search in place of TPE.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rule 7 caps the training window at the latest 252 sessions, calling this our choice. The paper states that training is an expanding prefix: each fold includes all prior observations. The cap makes it a rolling window, changing the selected settings and therefore trades. Use all bars before each retuning date, without a cap. (the paper: "The next fold expands training to include all prior observations")

## Notes from extraction to coding
The training window is expanding from the first available bar, so do not truncate history. Efficiency: trade sequences depend only on (N, g_in, g_out, H, stop), 720 variants per stock; w only changes compounding, equity *= 1 + w*(exit_open/entry_open - 1), so apply the six w values to the same trade returns. Because every training window starts at the same bar and the simulation is causal, one forward pass per variant with running equity is enough: read each variant's equity (open position marked to the last close) at each retuning date, instead of re-simulating the whole prefix. Any caching must give the same result as recomputing from scratch on the data up to the decision time. Compute features once per N (causal rolling operations) and vectorise the state machine across variants. Features at the very start of the data are invalid until warmed up.

In the training simulation the stop is checked on each bar close against the entry fill (next bar's open), and max hold and exit rules are the same as live. A decision on bar t fills at the open of bar t+1. No entry is possible if G, F or the up-close flag is undefined. When long and G is undefined, the position stays unless the up-close, stop or max-hold rule fires.

After a retuning, an open position uses the new N, g_in, g_out and H for its signal exits, but keeps the stop and w fixed at entry. If state cannot be stored, recover them from the settings in force on the entry date.

Half-days simply have fewer bars. Overnight gaps are part of the first bar's return. SPY is signal-only. When one stock changes state, restate the other stocks' current targets (w/6 or 0).

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volume-propulsion-hourly-khoong-2026 --match yes` (or `--match no --note "..."`)
