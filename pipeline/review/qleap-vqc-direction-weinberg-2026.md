# QLEAP: Simulated Shallow Quantum Classifier for Next-Day Direction (`qleap-vqc-direction-weinberg-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: QLEAP: A Shallow Variational Quantum Classifier for Short-Horizon Financial Direction Prediction (Abraham Itzhak Weinberg, 2026). https://doi.org/10.2139/ssrn.7767678
- Found by: ssrn (`doi:10.2139/ssrn.7767678`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's strategy is a daily long/short direction call made by a shallow variational quantum classifier fed with technical indicators. Both the indicators and the small simulated circuit can be built from daily closes and trained inside the price window with numpy. Only the abstract is available, so the instruments, indicators, circuit and training details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Vectorise the statevector simulation over samples: hold the state as an array of shape (n_samples, 16) with real amplitudes, since RY and CNOT keep amplitudes real. Use the basis index convention qubit i = bit i of the index and keep it consistent. RY(t) = [[cos(t/2), -sin(t/2)], [sin(t/2), cos(t/2)]]. Z on qubit 0 is +1 when bit 0 is 0. For the parameter-shift gradient, dE/dtheta = (E(theta + pi/2) - E(theta - pi/2))/2, and dL/dtheta = mean((p_up - y) * a * dE/dtheta). Keep each ETF's fitted parameters, means and stds in strategy state keyed by ticker, together with the (year, month) of the last fit; refit when that month differs from the current decision date's month. If state does not persist between calls, refit whenever no parameters are cached. The result must be deterministic: always reinitialise from default_rng(0) at every refit, so a refit never depends on the previous fit. Required history is at least 500 + 21 sessions. If an ETF has fewer than 500 complete training samples, set its weight to 0. Clip the sigmoid input to [-30, 30] for numerical safety, and clip p in the log terms to [1e-7, 1 - 1e-7].

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review qleap-vqc-direction-weinberg-2026 --match yes` (or `--match no --note "..."`)
