# Sin Stocks Minus Comparable Consumer Stocks (`sin-stocks-hong-2009`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The price of sin: The effects of social norms on markets (Harrison G. Hong, Marcin T. Kacperczyk, 2009). https://doi.org/10.1016/j.jfineco.2008.09.001
- Found by: openalex (`doi:10.1016/j.jfineco.2008.09.001`); text used: open-access PDF (https://dlc.dlib.indiana.edu/bitstreams/10819c98-8df9-4d40-9362-3654c7759c5b/download), read in memory, references and proofs removed (4,565 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is industry membership (alcohol, tobacco, gaming against related consumer industries), which a fixed industry classification applied to point-in-time S&P 500 members can reproduce using prices only. The paper's long sin, short comparables portfolio can therefore be tested, although only on large caps.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The universe is ["SP500"]; keep the two ticker lists as constants and intersect them with the columns received on the decision date (those are the point-in-time members). Class-share and renamed symbols may be spelled differently in the data: accept both 'BF-B' and 'BF.B' for Brown-Forman, and also match 'KVUE'-free aliases only as listed here, plus 'WYND' as an alias of WYN. Never count the same company twice. A listed ticker that is absent from the columns is simply skipped. 'Valid adjusted close' means a non-NaN value on the decision date itself. No lookback is needed, so the first rebalance can be the first month-end of the backtest. Return zero weight for every other column.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sin-stocks-hong-2009 --match yes` (or `--match no --note "..."`)
