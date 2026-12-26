# Volatility Timing of the UK Equity Market (`vol-timing-foran-2017`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Mutual fund skill in timing market volatility and liquidity (Jason Foran, Niall O’Sullivan, 2017). https://doi.org/10.1002/ijfe.1580
- Found by: openalex (`doi:10.1002/ijfe.1580`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a clear timing behaviour, lowering market beta when conditional volatility is above normal, which can be tested with daily prices of a UK equity ETF. The test is a loose proxy, because the paper studies fund managers' skill rather than proposing this rule, and its liquidity-timing and fund-selection parts need unavailable data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop missing prices before computing returns. The 504-session average uses only values of s produced by the recursion (from the 61st return onward), so at least about 565 price observations are needed. The history window of about 700 sessions is enough. Recompute the recursion from scratch on each call so the result is deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vol-timing-foran-2017 --match yes` (or `--match no --note "..."`)
