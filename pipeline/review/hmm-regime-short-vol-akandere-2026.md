# HMM Regime-Filtered Short Volatility (`hmm-regime-short-vol-akandere-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Hidden Markov Volatility Regimes: Baum-Welch Learning, Forward-Looking Wasserstein Filters, Q-Learning, and When Signatures Matter (Akin Kaan Akandere, 2026). https://doi.org/10.2139/ssrn.7754138
- Found by: ssrn (`doi:10.2139/ssrn.7754138`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The tradable idea in the abstract is to sell variance only when a hidden Markov volatility filter says the market is not in the turbulent regime. The filter can be estimated from daily index returns, and a short VIX-futures ETF stands in for the variance-swap book, so a loose proxy test is possible.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The abstract says regime-filtered variance selling raises the out-of-sample Sharpe ratio of a laddered variance-swap book from 1.75 to 2.33 (S&P 500/VIX data, 1990-2022). The specification differs from our ETF proxy and the figure comes from the abstract only, so it is not recorded.

## Notes from extraction to coding
Use log returns of ^GSPC closes. Implement Baum-Welch with scaling factors (normalise alpha at each step) to avoid underflow. Re-estimate the initial distribution from gamma at t=0, or keep it fixed at 0.5/0.5; either is acceptable, but be consistent. If EM produces NaN, fall back to the previous day's decision, or to weight 0 if there is none. Turbulent state = argmax of fitted variance. The filtered probability is the normalised forward variable at the final observation. Only SVXY carries a nonzero weight. Returning the same weights every day is fine because the engine charges costs only on changes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hmm-regime-short-vol-akandere-2026 --match yes` (or `--match no --note "..."`)
