# Augmented Price-path Signal (ridge proxy) on S&P 500 Stocks (`aps-ridge-pricepath-sumani-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: APS: Multi-resolution Neural and Linear Price-path Signals beyond Momentum in Large U.S. Stocks (Sparsh Sumani, Shreya Jain, Divya Agrawal, Paridhi Ramtani, 2026). https://doi.org/10.2139/ssrn.7692102
- Found by: ssrn (`doi:10.2139/ssrn.7692102`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. APS is a monthly cross-sectional stock ranking built only from past prices (and volume) of large US stocks. A price-only proxy works with the engine: a ridge regression retrained each month inside the window on S&P 500 members, using price-path features at monthly and daily resolution. The neural network itself and the volume inputs cannot be reproduced, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-ends are the last available session of each calendar month in the price index. Daily returns use simple pct_change. For each training cross-section, compute features using only data up to that feature date: slice the window and recompute. Drop stocks with any NaN feature or target in a given cross-section. Ridge: X is (n_obs x 11), y is (n_obs); beta = solve(X.T@X + lam*I, X.T@y) with lam = 1.0*n_obs. The decile count is floor(0.1*N), with a minimum of 1. Return 0 for SPY explicitly. Features 1 to 4 need 252 sessions plus training months: 252 + about 11*21 is within the 500-session limit. If the available history is shorter, use as many cross-sections as possible and require at least 6.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review aps-ridge-pricepath-sumani-2026 --match yes` (or `--match no --note "..."`)
