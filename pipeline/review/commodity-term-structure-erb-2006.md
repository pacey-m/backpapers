# Commodity Futures Term Structure (Long Backwardation, Short Contango) (`commodity-term-structure-erb-2006`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Strategic and Tactical Value of Commodity Futures (Claude B. Erb, Campbell R. Harvey, 2006). https://doi.org/10.2469/faj.v62.n2.4084
- Found by: openalex (`doi:10.2469/faj.v62.n2.4084`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's best-known tactical rules (term structure and momentum in commodities) need only futures prices and roll yields, which the engine provides. Only the abstract is available, so the details are standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe columns are the '=F' tickers. Use the engine's annualised roll yield per future on the decision date; do not compute it from back-adjusted price levels. Break ties in roll yield by ticker name so the result is deterministic. With k = floor(n/3) the long and short sets never overlap. Always return explicit zero weights for unselected markets. No price history lookback is needed, so the first decision can be the first month-end of the backtest.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-term-structure-erb-2006 --match yes` (or `--match no --note "..."`)
