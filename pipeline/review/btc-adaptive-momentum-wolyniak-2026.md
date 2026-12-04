# Bitcoin Short-Term Momentum with Information-Ratio Threshold Selection (`btc-adaptive-momentum-wolyniak-2026`)

- Outcome: **published** on 2026-12-04 (AI-generated, unverified)
- Paper: From Forecast Error to Trading Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly Bitcoin (Jan Wołyniak, Robert Ślepaczuk, 2026). https://arxiv.org/abs/2612.03609
- Found by: arxiv (`arxiv:2612.03609#hourly-btc-momentum-with-adaptive-threshold`); text used: arXiv HTML (https://arxiv.org/html/2612.03609)
- One of several strategies in this paper: Hourly BTC momentum with adaptive threshold: Same as the reversal rule, but follow the sign of the last hourly Bitcoin return when its size exceeds the threshold. The threshold is chosen by the trailing one-year information ratio, with cash as the default.
- Model: claude-opus-5-5
- Decision: replicate. The momentum control needs only a Bitcoin price series: a threshold on the latest return, chosen by its trailing information ratio, with cash as the default. Yahoo's BTC-USD daily closes can carry it, but only as a daily rather than hourly version, so it is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: -0.55, annual return: -0.063, annual vol: 0.1069
- Where: Momentum control (last hourly return, IR*-selected threshold, 10 bp, one-minute-delayed opens, hourly BTC 2018-2025): Sharpe -0.55 from Table B.2; ARC -6.30% and net -38.60% from Table 5; ASD 10.69% from Table B.1. Hourly specification, not the daily adaptation.

## Notes from extraction to coding
Recompute all 21 candidate accounts from the available price window on each call, which is cheap: at most about 700 sessions. Build the signal series e_s = r_s for every session in the window. Candidate positions p_s(tau) follow from e_s. The candidate return realised at index s+2 uses p_s and the change p_s - p_{s-1}, with p = 0 before the first index. Only include returns whose end index is <= t, the current decision date. Take the last 252 of these. Use log1p for ARC; the cost-adjusted factor is always positive at these sizes, but guard against non-positive values anyway by treating such a candidate as ineligible. For ties in IR*, compare with a tolerance of about 1e-12 and prefer the larger tau. On early dates with fewer than 24 realised candidate returns, return weight 0. Return the full target weight every day; the engine handles turnover.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-adaptive-momentum-wolyniak-2026 --match yes` (or `--match no --note "..."`)
