# Country Equity Momentum, Winners Minus Losers (`country-momentum-asness-1997`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Parallels Between the Cross-Sectional Predictability of Stock and Country Returns (Clifford S. Asness, John M. Liew, Ross L. Stevens, 1997). https://doi.org/10.3905/jpm.1997.409606
- Found by: openalex (`doi:10.3905/jpm.1997.409606`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's country momentum effect (ranking equity markets on their past one-year return) can be tested with daily prices of long-listed country ETFs. The book-to-market and market-size country signals need data we do not have, so only momentum is implemented here.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the daily history by taking the last available close in each calendar month. With month-end series m, where m[-1] is the current month, the signal is m[-2] / m[-13] - 1, so at least 13 month-ends are needed. Make sure floating-point rounding does not push the sum of absolute weights above 2 (for example, scale by 0.999999 if needed). SPY is traded, not just used as a signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-momentum-asness-1997 --match yes` (or `--match no --note "..."`)
