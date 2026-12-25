# 10-Month Moving-Average Timing for a Turkish Investor's Asset Mix (`gtaa-turkey-memisoglu-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Does trend-following protect real wealth under high inflation? Evidence from Turkey (Ahmet Memişoğlu, 2026). https://doi.org/10.5281/zenodo.25498563
- Found by: openalex (`doi:10.5281/zenodo.25498563`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea is Faber's 10-month moving-average timing rule on a Turkish investor's asset classes, which can be tested with daily closes of US-listed ETF proxies. Only the abstract is available, and the lira perspective can only be approximated in dollars, so this is a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.69, annual return: None, annual vol: 0.117
- Where: Abstract: equal-weight timed portfolio of five asset classes for a Turkish investor, September 2006 to November 2026 (buy-and-hold Sharpe 0.52). The abstract gives a real CAGR of 5.5%, not entered as annual_return because it is inflation-adjusted. It does not say how the Sharpe ratio and volatility are defined (real or nominal).

## Notes from extraction to coding
Build month-end values by grouping the available daily closes by calendar month and taking the last non-missing close of each; the decision date is the current month's value. About 210 sessions of history are enough. Each ETF is evaluated independently.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gtaa-turkey-memisoglu-2026 --match yes` (or `--match no --note "..."`)
