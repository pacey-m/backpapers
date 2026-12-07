# Markov-Switching Volatile-Regime Timing on South African Equities (`ms-volatile-regime-timing-flint-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Understanding Drawdowns: Evidence, Models and Decision Rules (Emlyn Flint, Florence Chikurunhe, Luke van Schaik, 2026). https://doi.org/10.2139/ssrn.7685787
- Found by: ssrn (`doi:10.2139/ssrn.7685787#markov-switching-volatile-regime-timing`); text used: abstract only (no open full text)
- One of several strategies in this paper: Markov-switching volatile-regime timing: Fit a two-state Markov-switching autoregressive model to daily or weekly equity index returns (e.g. EZA). Hold equities when the filtered probability of the volatile regime is below a threshold (e.g. 0.5) and cash otherwise, rebalancing weekly.
- Model: claude-opus-5-5
- Decision: replicate. The abstract says the filtered volatile-regime probability from a two-state Markov-switching autoregressive model is a useful market-stress indicator. That probability can be computed from daily prices of a South African equity ETF (EZA) with numpy only. Its regime-probability signal is distinct from the main entry's drawdown-depth recovery-frontier rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the Hamilton filter in probability space, normalising each step, and accumulate the log-likelihood as the sum of the log normalising constants. Kim smoother: P(s_t|T) = P(s_t|t) * sum_j [p_{s_t,j} * P(s_{t+1}=j|T) / P(s_{t+1}=j|t)]. Guard the divisions with a small epsilon (1e-300). Joint smoothed probabilities for the transition update: xi_t(i,j) = P(s_t=i|t) * p_ij * P(s_{t+1}=j|T) / P(s_{t+1}=j|t). M-step for each state: solve the 2x2 weighted normal equations. If the system is singular (weight sum below 1e-8), keep the previous parameters for that state. Use the gaussian density with the floored sigma. After the final EM iteration, rerun the filter with the final parameters to get the filtered probability at the last date. If fewer than 501 closes are available or any NaN appears in the window, return zero weight in EZA. Weights: {'EZA': 1.0} or {'EZA': 0.0}. Everything must be deterministic: no random restarts.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ms-volatile-regime-timing-flint-2026 --match yes` (or `--match no --note "..."`)
