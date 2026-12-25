# Tactical Max-Sharpe Allocation with Property for a Superannuation-Style Portfolio (`superalloc-reddy-2016`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Evaluation of Australian industry superannuation fund performance; asset allocation to property (Wejendra Reddy, 2016). https://doi.org/10.1108/jpif-12-2015-0084
- Found by: openalex (`doi:10.1108/jpif-12-2015-0084`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's constrained, periodically re-optimised allocation across seven asset classes can be tested with daily ETF prices. Only the abstract is available, so the model details are assumed and the test is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Maximise the Sharpe ratio deterministically with numpy. One way is projected gradient ascent starting from the strategic weights: project each step onto {lower <= w <= upper, sum w = 1} by bisecting on a shift tau in clip(v - tau, lower, upper). Use a backtracking step size and at most about 2000 iterations. Guard against a near-zero standard deviation (floor it at 1e-8). BIL has zero excess return and zero excess variance. The turnover-limited step is a convex combination with the previous weights; if drifted holdings sit slightly outside the bounds, leave them as they come out of that formula. Renormalise current holdings to sum to 1 before using them as previous weights. Month-end closes should come from the price history grouped by calendar month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review superalloc-reddy-2016 --match yes` (or `--match no --note "..."`)
