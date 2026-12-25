# Short-Term Reversal in Individual Stocks (`streversal-jegadeesh-1990`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Evidence of Predictable Behavior of Security Returns (Narasimhan Jegadeesh, 1990). https://doi.org/10.1111/j.1540-6261.1990.tb05110.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1990.tb05110.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's best-known signal, one-month reversal in individual stocks, needs only daily closes and can be tested long-short on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last available session of each calendar month in the supplied price window. Exclude stocks with a missing value at either date (do not forward-fill across the month). Break ties deterministically by ticker name. If n is 0, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review streversal-jegadeesh-1990 --match yes` (or `--match no --note "..."`)
