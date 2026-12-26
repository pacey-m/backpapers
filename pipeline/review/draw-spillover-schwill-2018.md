# Large-Draw Spillover between EUR/USD and GBP/USD (`draw-spillover-schwill-2018`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Entropy Analysis of Financial Time Series (Stephan Schwill, 2018). https://arxiv.org/abs/1807.09423
- Found by: arxiv (`arxiv:1807.09423`); text used: arXiv HTML (https://arxiv.org/html/1807.09423), references and proofs removed (12,277 characters), cut to the first 200,000 of 240,104 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The thesis is an entropy analysis rather than a trading paper, but it reports that large multi-day moves in EUR/USD and GBP/USD carry information about each other, which can be tested as a daily cross-currency lead-lag rule. The trading direction and holding period are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
For each leg, compute the 500 log returns r of the leader. Label runs sequentially: a new run starts when a non-zero return has the opposite sign to the last non-zero return. Zero returns belong to the current run. Leading zeros belong to the first run. The completed draws are all runs except the first and the last (the run in progress today). The running value on day u is the cumulative sum within u's run up to u. Use numpy.quantile with default linear interpolation. Require the signal's sign to match naturally: a positive running value can only trigger +1 if it is >= the upper threshold, and a negative one can only trigger -1 if it is <= the lower threshold. Return the full target weights every day, so positions close when the 4-day window holds no signal. Drop missing prices before computing returns.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review draw-spillover-schwill-2018 --match yes` (or `--match no --note "..."`)
