# Margin-Calibrated EWMA Risk Budget on Gold and 2-Year Treasury Futures (`ewma-margin-gold-2y-ho-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: When Does Uncertainty Calibration Exhaust the Risk Budget? Mathematical Feasibility Analysis and a Convergence-Audited Neural–EWMA Comparison (Hien Ho, Jinho Cha, Han Sahng Min, Long K. Pham, Ho Thi Hoang Luong, 2026). https://doi.org/10.3390/ijfs14110327
- Found by: openalex (`doi:10.3390/ijfs14110327#margin-calibrated-ewma-risk-budget-on-gold-and-2-year-treasu`); text used: full text (https://www.mdpi.com/2227-7072/14/11/327/pdf), read in memory, references and proofs removed (5,775 characters)
- One of several strategies in this paper: Margin-calibrated EWMA risk budget on gold and 2-year Treasury futures: The same five-session rule (EWMA forecast, 90th-percentile margin over 126 scores, 12% limit, 80/20 target, daily rebalancing to the target) with GC=F as the risky leg and ZT=F as the defensive leg.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's EWMA controller (five-session forecast, 90th-percentile margin, 12% budget, tracking-turnover choice) needs only daily returns. Applying it unchanged to gold and 2-year Treasury futures is a direct test of the authors' rule on another market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: 0.0785
- Where: Table 7, p. 26: EWMA, 12% mandate, 50% cash cap, on SPY/SHY (not gold and 2-year futures), net of 5 bp costs with cash carry. The paper reports certainty-equivalent return (6.03%) but no Sharpe ratio or mean return.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, p. 5); our own choice: GC=F and ZT=F replace SPY and SHY; close-to-close returns instead of open-to-open
- Rule 2: found in the paper (Section 3.4, p. 7); our own choice: trading at the next close instead of the next open
- Rule 3: found in the paper (Section 3.2, p. 6); our own choice: no demeaning, initialisation and multiplication by 5
- Rule 4: found in the paper (Section 2.3, p. 4)
- Rule 5: found in the paper (Section 3.3, p. 6); our own choice: linear interpolation; no position with fewer than 35 scores
- Rule 6: found in the paper (Introduction, p. 2); our own choice: 0.005 step for sleeve exposure
- Rule 7: found in the paper (Section 3.4, p. 7)
- Rule 8: found in the paper (Section 3.4, p. 7)
- Rule 9: found in the paper (Section 3.4, p. 7)

## Notes from extraction to coding
Five-session calendar: the price window rolls, so do not count from the window start. Count NYSE sessions from 2017-12-12 deterministically, for example with np.busday_count and a holiday list built by rule (New Year, MLK Day, Presidents Day, Good Friday, Memorial Day, Juneteenth from 2022, Independence Day, Labor Day, Thanksgiving, Christmas, with weekend observance, plus the closures on 2018-12-05 and 2025-01-09). A decision date has a session count divisible by 5.

Calibration epochs are t-10, t-15, ..., up to 126 of them (t-5 has not matured, since it needs the return at t+1). Returns at e+2..e+6 are the close-to-close returns ending on those sessions. Run one EWMA recursion over the whole window, initialised with the outer product of the first return, and read Qhat at each epoch. Require about 20 returns before an epoch's forecast counts.

On non-decision days, return the last target again so the engine rebalances back to it. If the engine gives no access to the previous target, recompute it by running the decision chain over earlier epochs in the window, starting from (0.8, 0.2, 0). The turnover penalty is small, so this has little effect.

Drifted portfolio: u_i*(1+r_i)/(1+u_gold*r_gold+u_ZT*r_ZT), with the latest daily return and r_cash = 0. At the first decision use (0.8, 0.2, 0).

Vectorise the search over the 101 x 201 (s, w) grid. Use a small tolerance (1e-12) in the admissibility test. Break ties by the first minimum. Clip tiny negative quadratic forms to zero before the square root.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 800 needs 46 more sessions before 2015-01-02; reduce lookback or move config.DATA_START earlier

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ewma-margin-gold-2y-ho-2026 --match yes` (or `--match no --note "..."`)
