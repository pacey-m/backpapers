# Gated Payoff-Weighted Net Profit Maximization (G-PWNPM) on Developed-Country ETFs (`gated-pw-npm-olps-xie-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Gated Payoff-Weighted Net Profit Maximization For Online Portfolio Selection With Transaction Costs (Grace Chengrong Xie, Alvey Qianli Lin, Wai Ki Ching, 2026). https://arxiv.org/abs/2611.29552
- Found by: arxiv (`arxiv:2611.29552`); text used: arXiv HTML (https://arxiv.org/html/2611.29552)
- Model: claude-opus-5-5
- Decision: replicate. G-PWNPM is a fully specified online portfolio rule that uses only past daily price relatives, so it can be run on a fixed universe of liquid country ETFs that stands in for the paper's MSCI World country-index dataset. The engine's state limit is handled by replaying the algorithm over the available price window at each decision.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Vectorise over experts (19) and assets (22): arrays of shape (19, n) for f, h, M1 and M0, and shape (19,) for wealth S. Forecasts f_t depend only on prices before period t; compute them at the start of each period t, and after the loop compute f for period T+1 from f_T and r_T. Clip u to [-50, 50] before exponentiating. Index periods from 1 as in the paper: period t uses r_t, and the first six periods use f = 1 and equal weights. If fewer than about 110 sessions are available (the gate cannot be active), still run the algorithm; with w = 1 it is plain payoff-weighted NPM. The fund's own pre-trade weights are not needed to compute its target, so do not simulate fund wealth. The result must be non-negative and sum to 1; renormalise for floating-point error.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review gated-pw-npm-olps-xie-2026 --match yes` (or `--match no --note "..."`)
