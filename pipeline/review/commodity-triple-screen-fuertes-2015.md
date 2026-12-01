# Commodity Momentum and Low Idiosyncratic Volatility Screen (Triple-Screen Proxy) (`commodity-triple-screen-fuertes-2015`)

- Outcome: **published** on 2026-12-01 (AI-generated, unverified)
- Paper: Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility (Ana-María Fuertes, Joëlle Miffre, Adrián Fernández-Pérez, 2015). https://doi.org/10.1002/fut.21656
- Found by: openalex (`doi:10.1002/fut.21656`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/6418/1/JFM_SSRN_13Jan2014.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. Two of the paper's three signals, past performance and idiosyncratic volatility against a broad commodity index, can be computed from daily prices of single-commodity ETFs. The roll-yield signal needs front and second futures prices that Yahoo does not provide, so we test the momentum plus idiosyncratic-volatility screen as a low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.5213, annual return: 0.0561, annual vol: 0.1077
- Where: Table 7, IVol-Mom double-screen strategy, R = 12 column. Fully collateralized long-short excess returns, February 1985 to August 2011, before transaction costs. This is the paper's specification closest to our Mom plus IVol rules. The full triple screen with R = 12 (Table 4, long-short) reports Sharpe 0.7722, return 0.0827 and volatility 0.1071.

## Notes from extraction to coding
Month-end closes come from the last session of each calendar month in the price index. The current rebalance date counts as a month-end, and the momentum base is the month-end close 12 calendar months earlier; if that month-end is not in the window, the ETF is ineligible. For IVol, use the last 253 closes to get 252 daily returns. Align the ETF and GSG on common dates and drop the ETF if any return in the window is NaN. Compute OLS with numpy: residual = y - (a + b*x), with standard deviation ddof=2. Use pandas rank(method='average') for per-signal scores. For momentum, ascending rank means a higher return gets a higher score; for IVol, a lower value gets a higher score. Implement the total-score tie-break deterministically by sorting on (total score descending, momentum score descending, ticker ascending). GSG must always be returned with weight 0. The first decision is the first month-end with 12 months of month-end history and 252 sessions of returns, which is available by 2018-01 given data from 2015.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-triple-screen-fuertes-2015 --match yes` (or `--match no --note "..."`)
