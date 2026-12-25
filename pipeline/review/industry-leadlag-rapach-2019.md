# Industry Rotation from Cross-Industry Lead-Lag Forecasts (LASSO) (`industry-leadlag-rapach-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Industry Return Predictability: A Machine Learning Approach (David E. Rapach, Jack Strauss, Jun Tu, Guofu Zhou, 2019). https://doi.org/10.3905/jfds.2019.1.3.009
- Found by: openalex (`doi:10.3905/jfds.2019.1.3.009`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal uses only lagged industry returns, which liquid US industry ETFs can proxy. The much shorter estimation window and the reliance on the abstract alone make it a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement the LASSO in numpy (coordinate descent on standardised columns; tolerance about 1e-6, at most about 500 sweeps per lambda). Skip any solution where n-k-1 <= 0. Guard RSS with a small floor before taking the log. Month-end closes: group the history by calendar month and take the last row of each; the current date is a month-end. If any ETF lacks a price in a month, drop the pairs that use that month; if fewer than 30 ETFs have a current monthly return, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review industry-leadlag-rapach-2019 --match yes` (or `--match no --note "..."`)
