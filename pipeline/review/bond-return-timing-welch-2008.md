# Equity Market Timing with Last Month's Long Treasury Return (`bond-return-timing-welch-2008`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A Comprehensive Look at The Empirical Performance of Equity Premium Prediction (Ivo Welch, Amit Goyal, 2008). https://doi.org/10.1093/rfs/hhm014
- Found by: openalex (`doi:10.1093/rfs/hhm014#long-term-bond-return-premium-timing`); text used: open-access PDF (https://repec.som.yale.edu/icfpub/publications/2412.pdf), read in memory, references and proofs removed (8,195 characters)
- One of several strategies in this paper: Long-term bond return premium timing: Monthly rolling regression of the S&P 500 excess return on the previous month's long Treasury total return (TLT, signal only). Long SPY if the forecast is above the historical mean, short if below.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The long-term government bond return predictor can be computed from daily ETF prices: TLT for the signal, BIL for the risk-free return and SPY for the market. The engine's history limit forces a much shorter estimation window than the paper's, so the test is a loose one.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group the history by calendar month and take the last non-missing close of each month; the decision date is the month's last session, so the current month counts. With n month-end closes there are n-1 returns and n-2 regression pairs, and the latest x is used only for the forecast. Require at least 24 pairs. Drop any month where one of the three prices is missing before computing returns. Compute OLS with plain numpy (slope = cov(x, y) / var(x), intercept = mean(y) - slope * mean(x)). The universe includes TLT and BIL, and their returned weights must be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bond-return-timing-welch-2008 --match yes` (or `--match no --note "..."`)
