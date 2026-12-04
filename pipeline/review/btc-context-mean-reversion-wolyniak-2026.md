# Bitcoin Context-Mean Reversion with Adaptive IR Threshold (daily GBTC proxy) (`btc-context-mean-reversion-wolyniak-2026`)

- Outcome: **published** on 2026-12-04 (AI-generated, unverified)
- Paper: From Forecast Error to Trading Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly Bitcoin (Jan Wołyniak, Robert Ślepaczuk, 2026). https://arxiv.org/abs/2612.03609
- Found by: arxiv (`arxiv:2612.03609#hourly-btc-context-mean-reversion-with-adaptive-threshold`); text used: arXiv HTML (https://arxiv.org/html/2612.03609)
- One of several strategies in this paper: Hourly BTC context-mean reversion with adaptive threshold: Each hour, take a position in the direction of the 512-hour mean close relative to the current close (long when the mean is above the close, short when below) when the gap exceeds a threshold, otherwise stay flat. The threshold is chosen by the trailing one-year information ratio, with cash as the default.
- Model: claude-opus-5-5
- Decision: replicate. The context-mean signal (moving average of past closes relative to the current close) and its trailing information-ratio threshold selector use only prices. It can be approximated on daily closes of a listed Bitcoin proxy (GBTC). Hourly Bitstamp BTC is not available to the engine, so this is a loose, low-confidence daily proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: -0.46, annual return: -0.1243, annual vol: 0.2321
- Where: Context-mean active control under the hourly IR*-based threshold selector, 10 bp charge, one-minute-delayed marks on hourly BTC 2018-2025. Sharpe (zero-cash, arithmetic) from Table B.2, ARC from Table 5, ASD from Table B.1. This is hourly BTC, not the daily GBTC proxy.

## Notes from extraction to coding
Compute everything from the close series in the price window. For each past session s (from index 20 onward, so that the 21-close mean exists), compute e_s and the 21 candidate positions. Candidate returns use r between closes s+1 and s+2, so only s <= t-2 are usable at decision date t. Build each candidate's return path over the last up-to-252 usable rows. Start each candidate from p = 0 at the first row of that window, so the first row's cost is 0.0005*|p|. Recomputing the rolling window from flat each day is fine. Use log1p for ARC and np.std with ddof=1 for ASD. Treat ASD == 0 or a non-finite score as ineligible. Tie-break: if two IR* values are exactly equal, prefer the larger tau; cash beats any score <= 0. NaN closes: drop them before computing. If GBTC has fewer than 21 + 2 + 24 valid closes, return weight 0. Return the explicit weight every day (do not use 'no change').

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-context-mean-reversion-wolyniak-2026 --match yes` (or `--match no --note "..."`)
