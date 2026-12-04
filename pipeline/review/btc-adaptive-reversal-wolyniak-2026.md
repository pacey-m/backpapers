# Bitcoin Reversal with Information-Ratio Threshold Selection (`btc-adaptive-reversal-wolyniak-2026`)

- Outcome: **published** on 2026-12-04 (AI-generated, unverified)
- Paper: From Forecast Error to Trading Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly Bitcoin (Jan Wołyniak, Robert Ślepaczuk, 2026). https://arxiv.org/abs/2612.03609
- Found by: arxiv (`arxiv:2612.03609#hourly-btc-reversal-with-adaptive-threshold`); text used: arXiv HTML (https://arxiv.org/html/2612.03609)
- One of several strategies in this paper: Hourly BTC reversal with adaptive threshold: Each hour, take a position opposite to the sign of the last hourly Bitcoin return when its size exceeds a threshold, otherwise stay flat. The threshold comes from the same 21-value grid and is chosen by the trailing one-year information ratio of each threshold's account, with cash as the default; trades execute at the next minute's open at 10 bp per unit of exposure change.
- Model: claude-opus-5-5
- Decision: replicate. The reversal control needs only Bitcoin prices: fade the last return when it is larger than an adaptively chosen threshold. It can be approximated on daily BTC-USD closes from Yahoo. The paper trades hourly Bitstamp BTC, so the test is a loose daily proxy and every compromise is documented.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: -0.05, annual return: -0.0055, annual vol: 0.0686
- Where: Hourly reversal control under the IR* threshold selector at 10 bp, 2018-2025. Sharpe is from Table B.2 (Matched financial controls, Reversal); ARC -0.55% is from Table 5; ASD 6.86% is from Table B.1. Cumulative net return is -4.06%.

## Notes from extraction to coding
Compute candidate accounts for all 21 bands vectorised over the available history. Use p_{k-2} for the return on session k, so a candidate only uses information the engine could have acted on. At decision t the newest usable row is the return realized at t, from the position decided at t-2. Cost per row is 0.001 * |p_{k-2} - p_{k-3}|, with the initial previous position = 0. Use log1p for ARC and guard against 1 + R <= 0 (treat as an invalid band). Require n >= 24 rows. Tie-break: among bands sharing the maximum positive score (compare with a small tolerance, e.g. 1e-12), pick the largest tau. Return weight 0 for the first sessions without enough history. Rebalance daily, returning the target every day: it changes only when the signal changes, so turnover is naturally sparse. If BTC-USD has a NaN on an NYSE session, forward-fill the last close before computing returns. The engine's 10 bp cost override applies to actual trades; the candidate-account costs inside the signal are computed separately as described.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-adaptive-reversal-wolyniak-2026 --match yes` (or `--match no --note "..."`)
