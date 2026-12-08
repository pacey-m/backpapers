# Critical Slowing: Trend-Gated Return Persistence on 30-Minute Bars (`critical-slowing-khoong-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Novel Physics-Inspired Trading Signals from OHLCV Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume Propulsion (Wei Hao Khoong, 2026). https://arxiv.org/abs/2612.08094
- Found by: arxiv (`arxiv:2612.08094`); text used: arXiv HTML (https://arxiv.org/html/2612.08094)
- Model: claude-opus-5-5
- Decision: replicate. The paper's rules are causal technical rules on OHLCV bars of US stocks at intraday intervals, so they can be computed from the engine's intraday bars. Critical Slowing is implemented as the main entry because it had the best median equity return at the 15- and 30-minute intervals; it is run at 30-minute bars with the paper's baseline parameters.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only completed 30-minute bars up to the decision time. Compute returns on the concatenated bar series across days, without resetting overnight. The holding counter counts completed 30-minute bars since the entry fill. A_{t-q} uses the same N-pair window shifted back by 10 bars. The first valid signal needs about 3N+q+2 = 132 bars (about 10-11 trading days); stay flat until then. If the variance of the lagged returns or the 3N-window variance is zero, treat the features as undefined: no entry, and an existing position is kept unless another exit condition (up-bar test, stop, max hold) fires. META traded as FB before June 2022: make sure the intraday history is mapped continuously. Each sleeve's weight is exactly 1/6 when long, with no rescaling across sleeves.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review critical-slowing-khoong-2026 --match yes` (or `--match no --note "..."`)
