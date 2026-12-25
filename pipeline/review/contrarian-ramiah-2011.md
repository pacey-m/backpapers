# Daily Contrarian Long-Short in Individual Stocks (`contrarian-ramiah-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Hot and Cold Strategies: Australian Evidence (Vikash Ramiah, Tafadzwa Mugwagwa, Tony Naughton, 2011). https://doi.org/10.1142/s0219091511002251
- Found by: openalex (`doi:10.1142/s0219091511002251`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, buying recent losers and shorting recent winners over very short horizons, needs only daily closes. It can be tested long-short on point-in-time S&P 500 members as a proxy for the ASX stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Do not forward-fill missing prices when computing the one-session return; a stock missing either close is ineligible. Break ties in returns by ticker name so the result is deterministic. Return a full target-weight set every session, with zero for names that left the selection or the index. Keep the sum of absolute weights at or below 2 despite floating-point rounding.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review contrarian-ramiah-2011 --match yes` (or `--match no --note "..."`)
