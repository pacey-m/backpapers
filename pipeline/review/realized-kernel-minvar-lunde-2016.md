# Minimum Variance from Composite Realized Kernels, Market-Hedged (`realized-kernel-minvar-lunde-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Econometric Analysis of Vast Covariance Matrices Using Composite Realized Kernels and Their Application to Portfolio Choice (Asger Lunde, Neil Shephard, Kevin Keith Sheppard, 2016). https://doi.org/10.1080/07350015.2015.1064432
- Found by: openalex (`doi:10.1080/07350015.2015.1064432`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's test is a daily minimum-variance portfolio built from intraday realized covariances, which can be approximated with free 5-minute bars on the US sector ETFs. Only the abstract is available and tick data on 437 stocks is out of reach, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use rebalance I with 5-minute bars and a single decision time "close". The current session's bars are complete at that time. A valid session has at least 20 returns on the common grid, so early-close days count. Skip invalid sessions and take the last 5 valid ones. Lagged products in RK never cross session boundaries. Solve the long-only minimum-variance problem deterministically with numpy only, for example with an active-set method or projected gradient onto the simplex with a fixed iteration count, starting from equal weights. Scale S (for example by 1e4) before optimising to avoid tolerance problems. Set tiny weights (below 1e-6) to zero. The SPY target is only the hedge weight -beta. If any ETF has a zero or non-finite variance in a session, treat that session as invalid.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review realized-kernel-minvar-lunde-2016 --match yes` (or `--match no --note "..."`)
