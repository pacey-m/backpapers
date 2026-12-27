# Dollar-Factor Beta Sort on Country Equity ETFs (`dollar-beta-country-karolyi-2021`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Is Currency Risk Priced in Global Equity Markets? (George Andrew Karolyi, Ying Wu, 2021). https://doi.org/10.1093/rof/rfaa026
- Found by: openalex (`doi:10.1093/rof/rfaa026#dollar-beta-sort-on-country-equities`); text used: abstract only (no open full text)
- One of several strategies in this paper: Dollar-beta sort on country equities: Each month, sort the country equity ETFs on their beta to the dollar factor (average foreign currency return), controlling for the market and carry factors. Buy the highest third and short the lowest third; the paper finds weaker evidence for this premium.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The dollar-factor beta can be estimated from daily closes of country equity ETFs, a global equity ETF and currency ETFs, so the long-short sort is testable. It is a different signal from a carry-beta sort, although the abstract reports weaker support for this premium.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build weekly closes by grouping the daily price frame by calendar week (Monday to Sunday) and taking the last available value in each group; keep the last 105 weekly closes to get 104 returns. A country ETF is eligible only if all 105 weekly closes are non-missing (do not forward-fill over leading gaps). Use numpy.linalg.lstsq with columns [1, MKT, DOL, CAR]. Sort by beta with the ticker as a deterministic tie-break. With all 38 eligible, n = 12. Signal-only tickers must get zero weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dollar-beta-country-karolyi-2021 --match yes` (or `--match no --note "..."`)
