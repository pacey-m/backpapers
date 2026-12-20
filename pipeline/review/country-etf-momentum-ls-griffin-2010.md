# Country ETF 12-1 Momentum Long-Short (`country-etf-momentum-ls-griffin-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Do Market Efficiency Measures Yield Correct Inferences? A Comparison of Developed and Emerging Markets (John M. Griffin, Patrick J. Kelly, Federico Nardari, 2010). https://doi.org/10.1093/rfs/hhq044
- Found by: openalex (`doi:10.1093/rfs/hhq044#country-etf-6-1-momentum-long-short`); text used: abstract only (no open full text)
- One of several strategies in this paper: Country ETF 6-1 momentum long-short: Monthly: rank country ETFs by 12-month return skipping the latest month; long the top 5 and short the bottom 5, equal weight.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Cross-sectional 12-1 momentum on country ETFs can be computed from free daily prices. It is a different signal from the library's short-term reversal entry for the same paper, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes from the daily history. A 12-month return with a 1-month skip needs 13 month-end prices, or about 273 sessions. Drop ETFs with NaN in the needed window, and rank only the rest. Ticker INDA (since 2012) and the others in the list are all expected to have data from 2016 or earlier.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-etf-momentum-ls-griffin-2010 --match yes` (or `--match no --note "..."`)
