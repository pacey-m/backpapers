# Commodity Long-Term Value Reversal (Losers minus Winners) (`commodity-value-reversal-boal-2021`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Rethinking Commodities (Fiona Boal, Jim Wiederhold, 2021). https://doi.org/10.3905/jai.2021.1.132
- Found by: openalex (`doi:10.3905/jai.2021.1.132#commodity-long-term-value-reversal`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity long-term value reversal: Monthly, rank the same commodity futures by how far the back-adjusted price has fallen over roughly the past two and a half years (the longest history available to the signal), go long the biggest losers third and short the biggest winners third.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A long-term value (reversal) sort across commodity futures needs only daily futures prices, which the engine has. The abstract mentions commodity risk premia without giving rules, so the construction details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last non-missing close in each calendar month from the history passed in. The reference month is exactly 30 calendar months before the decision month, so select it by calendar period, not by row offset in a frame that may have gaps. 30 months is about 630 sessions, within the roughly 700 available. If the history does not reach the reference month, return zero weights. A market with no price in the current month or in the reference month is not eligible. Non-positive prices (for example WTI in April 2020) make a market ineligible for that date. Sort by (signal, ticker) so the result is deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-value-reversal-boal-2021 --match yes` (or `--match no --note "..."`)
