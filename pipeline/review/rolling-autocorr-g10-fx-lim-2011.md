# Rolling Autocorrelation Regime Rule on G10 Currency Pairs (`rolling-autocorr-g10-fx-lim-2011`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: THE EVOLUTION OF STOCK MARKET EFFICIENCY OVER TIME: A SURVEY OF THE EMPIRICAL LITERATURE (Kian‐Ping Lim, Robert Brooks, 2011). https://doi.org/10.1111/j.1467-6419.2009.00611.x
- Found by: openalex (`doi:10.1111/j.1467-6419.2009.00611.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The survey's core idea is time-varying weak-form efficiency measured by rolling return autocorrelation. This can be turned into a rolling-autocorrelation gate on daily returns. The library already covers equity, crypto and futures versions, so this one is applied to G10 currency pairs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip a pair if it has fewer than 251 observations or the autocorrelation is NaN (set direction 0). Use log returns of the pair's daily price. Rolling window excludes nothing: it includes the decision date's return.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rolling-autocorr-g10-fx-lim-2011 --match yes` (or `--match no --note "..."`)
