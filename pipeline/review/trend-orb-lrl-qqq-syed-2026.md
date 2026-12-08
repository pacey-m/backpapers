# Trend-Filtered Opening-Range Breakout with Liquidity-Path Filter (QQQ) (`trend-orb-lrl-qqq-syed-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Tested Combo v2: Trend Opening-Range Breakout and Noise-Band Momentum with Liquidity-Path and Displacement Filters - Signal Rules, Mathematics and Trade-by-Trade Validation on NAS100 (Abdul Rasheed Syed, 2026). https://doi.org/10.5281/zenodo.24501219
- Found by: openalex (`doi:10.5281/zenodo.24501219`); text used: open-access PDF (https://zenodo.org/records/24501220/files/Syed_Tested_Combo_v2_Research_Paper.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper's strongest component, a trend-filtered opening-range breakout on the Nasdaq-100 with a 2R target, a mid-range stop and a key-level path filter, can be computed from intraday bars of QQQ. The overnight and London key levels cannot be built from regular-hours data, so the path filter is approximated with the prior-day levels only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 30-minute bars with decision times 10:30, 11:00, 11:30, 12:00, 12:30, 13:00, 13:30, 14:00, 14:30, 15:00, 15:30 and close-1. At each decision time the most recent completed 30-minute bar is the one opening 30 minutes earlier. Keep per-day state: whether a breakout has already occurred (used or cancelled), and the entry direction, S and T while in a trade. Reset the state at the start of each session. Derive daily closes for the 20-day SMA from the close of the last regular-hours bar of each session; skip days without 20 prior sessions or without a complete previous session for the levels. Skip half-days if the 15:30 bar is missing: still flatten at close-1. If a long's breakout close is above ORH, E > M, so rho > 0; if rho is 0 for any reason, skip the day. Only bars after the entry bar are used for stop and target checks. The 15:30 bar's close is not yet known at 15:30, so the check at 15:30 uses the 15:00 bar, and close-1 simply flattens. Return 'no change' on decision times with no action.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review trend-orb-lrl-qqq-syed-2026 --match yes` (or `--match no --note "..."`)
