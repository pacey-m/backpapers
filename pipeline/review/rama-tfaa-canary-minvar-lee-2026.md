# Risk-Aware Momentum Allocation (TIP Canary + Capped Minimum Variance) (`rama-tfaa-canary-minvar-lee-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Risk-Aware Momentum Allocation (RAMA): Combining Canary Momentum and Minimum-Variance Portfolio Construction (Sungkyu Lee, 2026). https://doi.org/10.2139/ssrn.7757240
- Found by: ssrn (`doi:10.2139/ssrn.7757240`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a fully price-based monthly ETF rule: a TIP momentum canary, top-6 momentum selection out of ten ETFs, and capped minimum-variance weights, with an IEF/BIL defensive switch. It can be implemented with daily ETF closes. The ten-ETF universe and the momentum formula are not given, so they are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes: take the last available close of each calendar month within the price window. The current decision date counts as the current month-end. Momentum needs 13 month-end closes; the covariance needs 33. If fewer than 33 are available for a selected asset, use all available monthly returns, with a minimum of 12; with fewer than 12, fall back to equal weights of 1/6. Solve the capped min-variance problem deterministically, for example with projected gradient descent: start from equal weights of 1/6, take steps of size 1/(2*max eigenvalue), and project onto {sum = 1, 0 <= w <= 0.25} by bisection on a shift tau with w = clip(v - tau, 0, 0.25). Run a fixed 2000 iterations or stop at a tolerance of 1e-10. Break momentum ties by ticker order. A TIP score of exactly 0 counts as risk-off.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rama-tfaa-canary-minvar-lee-2026 --match yes` (or `--match no --note "..."`)
