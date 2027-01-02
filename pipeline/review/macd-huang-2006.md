# MACD Crossover with Yearly Re-fitted Parameters on US Indices (`macd-huang-2006`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A TEST OF MACD TRADING STRATEGY (Bill X. Huang, Yong Soo Kim, 2006). https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/7584/etd2727.pdf
- Found by: openalex (`title:a test of macd trading strategy`); text used: full text (https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/7584/etd2727.pdf), read in memory, references and proofs removed (3,746 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a MACD crossover rule, long or short, whose parameters are re-fitted on past data and then applied out of sample, and it needs only daily closes. The three US indices among its ten can be traded through ETFs on the same indices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.7, out-of-sample test on ten indices); our own choice: Restriction to the three US indices, ETF instruments and equal one-third slices.
- Rule 2: found in the paper (Section 3.7, discussion of Table 3-15)
- Rule 3: found in the paper (Section 3.1 and Appendix C (MACDinitiate))
- Rule 4: found in the paper (Section 3.1 and Appendix C (MACDtradingsignal))
- Rule 5: found in the paper (Section 3.5, in-sample parameter bounds)
- Rule 6: found in the paper (Section 3.4, model description, and Appendix C (Optimizer2)); our own choice: A combination with no trade scores zero.
- Rule 7: found in the paper (Appendix C (ApplyStrategy2))
- Rule 8: found in the paper (Section 3.4, Strategy 2 definition)
- Rule 9: found in the paper (Section 3.7, applying-period conventions); our own choice: Timing of the year-end close-out under next-close execution.
- Rule 10: our own choice: Daily decision after the close and trading only when a direction changes.

## Notes from extraction to coding
Signal tickers (^DJI, ^IXIC, ^GSPC) always get weight 0. Vectorise the grid: loop over days with numpy arrays of the 3,915 combinations, or precompute the 30 EMAs per window and then the signal lines. Cache the chosen parameters by (index, year); the choice depends only on closes of years Y-2 and Y-1, so it is deterministic. Keep full float precision. For crosses at t-2 that fall before the first signal-line value, treat the equality case as no cross. The direction of a slice is that of the most recent cross dated in the current year; two same-direction crosses in a row (possible only through exact equality) leave the position unchanged, both in scoring and in applying. The first decision of the backtest must return the full target, even mid-year. If a year lacks two full prior calendar years of data, keep that slice in cash. When any slice changes, return all three ETF weights at +1/3, -1/3 or 0. With fast = 1 the fast EMA equals the close (a = 1, and 0^0 = 1 in the seed).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macd-huang-2006 --match yes` (or `--match no --note "..."`)
