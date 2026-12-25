# Mean Reversion Across National Stock Markets (`country-meanrev-balvers-2000`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Mean Reversion across National Stock Markets and Parametric Contrarian Investment Strategies (Ronald J. Balvers, Yangru Wu, Erik Gilliland, 2000). https://doi.org/10.1111/0022-1082.00225
- Found by: openalex (`doi:10.1111/0022-1082.00225`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is each national stock market's price relative to a reference market, which single-country ETFs can reproduce with daily closes. The long expanding estimation window cannot be supplied, so the test is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by grouping the history index by (year, month) and taking the last row of each group; the decision date is the last row of the current month. Take the last 33 such rows. Exclude any ETF with a NaN in those rows. SPY must be present; it has d = 0 and can be selected like any other ETF. Sort by d with ticker name as a tie-break for determinism. Return target weights for all universe tickers, with zeros for the unselected ones.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-meanrev-balvers-2000 --match yes` (or `--match no --note "..."`)
