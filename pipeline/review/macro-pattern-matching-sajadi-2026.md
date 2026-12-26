# Stock Selection by Matching Macroeconomic Patterns (`macro-pattern-matching-sajadi-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Online Portfolio Selection Using Macroeconomic Pattern Matching (Seyed Mehrzad Asaad Sajadi, Sasan Barak, Ali Fereydooni, 2026). https://doi.org/10.1016/j.jedc.2026.105480
- Found by: openalex (`doi:10.1016/j.jedc.2026.105480`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea (macro sensitivities, grouping of related stocks, then matching the current macro state to past ones) can be tested on S&P 500 stocks, with macro forces proxied by free daily yield indices and ETFs. Only the abstract is available, so most details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Stock columns are all columns other than the seven signal tickers. ^TNX and ^IRX are yields, so use first differences, not returns. Order stock columns alphabetically and break all ties (screening, clustering merges, neighbour distances, cluster winners) by that order or by the earlier date, so results are deterministic. The regressions can be solved for all stocks at once with numpy.linalg.lstsq, one design matrix per factor; fill any remaining missing stock returns with 0. Cluster 100 names with a plain numpy average-linkage loop (size-weighted distance update). If a stock's 50 analogue returns have zero standard deviation, set its score to 0. If fewer than 50 candidate analogue sessions exist, or fewer than 100 stocks are eligible, use what is available (with fewer than 10 stocks, hold cash).

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: weights_sane: 2017-12-28: weights() raised ValueError: assignment destination is read-only | deterministic: 2017-12-28: weights() raised ValueError: assignment destination is read-only | no_input_mutation: weights() raised ValueError: assignment destination is read-only

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macro-pattern-matching-sajadi-2026 --match yes` (or `--match no --note "..."`)
