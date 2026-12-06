# Information-Ratio-Maximising Sector Tilts Against an Equal-Weight Benchmark (`active-mvo-ew-sectors-rosaler-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: Reinforcement Learning of Active Weights for Portfolio Optimization (Joshua Rosaler, Keiko Kimura, Hanyi Chen, Guanchao Feng, Dan Mbanga, 2026). https://arxiv.org/abs/2612.04137
- Found by: arxiv (`arxiv:2612.04137#active-ir-maximising-mvo-sector-tilts-vs-equal-weight`); text used: arXiv HTML (https://arxiv.org/html/2612.04137)
- One of several strategies in this paper: Active IR-maximising MVO sector tilts vs equal weight: Each month, choose long-only active weights on the 11 sector SPDR ETFs relative to an equal-weighted benchmark. The weights maximise (mu·w_a − 2bp × turnover) / sqrt(w_a' Σ w_a), with mu and Σ from exponentially weighted daily returns (tau = 360 days, Ledoit-Wolf shrinkage on Σ), subject to the active weights summing to zero, no shorting, and at most 5% total turnover per month, solved with Dinkelbach's algorithm.
- Model: claude-opus-5-5
- Decision: replicate. The active mean-variance benchmark in this paper needs only daily closes of the sector SPDR ETFs. Its signal is a long-horizon exponentially weighted mean-return tilt with a covariance-based risk adjustment, which is a different engine from the paper's main reinforcement-learning entry, so it can be tested on its own.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.729, annual return: 0.1217, annual vol: 0.18
- Where: Table 2, Panel C (equal-weighted benchmark), MVO row with tau = 360, test period 2018-07-02 to 2026-09-25, net of costs, rf = 0. Net information ratio -0.098, net active return -0.18% per year.

## Notes from extraction to coding
Keep w_a_prev as strategy state across calls. If state is unavailable, reconstruct it from the current weights minus 1/N; do not use drifted weights unless needed. At the first decision w_a_prev = 0, so R(0) is undefined: treat it as 0 and accept the first move only if its R > 0. Each 0.0025 transfer adds up to 0.005 to turnover, so at most 10 transfers fit inside the 0.05 cap. A move that reverses part of an earlier move reduces turnover, and that is allowed. Compute turnover and cost relative to w_a_prev, not to the start of the current step. Check the no-shorting bound with a 1e-12 tolerance. Break ties between moves by the lowest (i, j) index order in the instrument list. Use float64 throughout. Returns with NaN (should not occur here) are dropped row-wise before estimation.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review active-mvo-ew-sectors-rosaler-2026 --match yes` (or `--match no --note "..."`)
