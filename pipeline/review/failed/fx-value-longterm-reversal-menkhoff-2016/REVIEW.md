# Currency Value via Long-Horizon Spot Reversal (G10 proxy) (`fx-value-longterm-reversal-menkhoff-2016`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Currency Value (Lukas Menkhoff, Lucio Sarno, Maik Schmeling, Andreas Schrimpf, 2017). https://doi.org/10.1093/rfs/hhw067
- Found by: openalex (`doi:10.1093/rfs/hhw067`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/14851/13/FXVALUE_Rev3_cepr.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's fundamentals-adjusted value signal needs CPI, GDP, net foreign assets and export quality, which are not available. Its own decomposition (Table 8) shows that the nominal spot-rate component (long-horizon currency reversal) carries much of the value premium, and that can be tested with G10 daily FX rates. I implement that proxy and rate confidence as low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.75, annual return: 0.0587, annual vol: 0.0781
- Where: Table 8, Panel B, rank portfolios, column '-Δ(5y) s' (negative 5-year nominal spot change), 22 currencies, 1976-2013 quarterly; it is the closest published match to the proxy signal.

## Notes from extraction to coding
If fewer than 691 observations are available for a pair on a decision date, return no change or zero weights. The signal for USD_BASE pairs is -ln(P_t/P_{t-690}). Pair weight = w_j for BASE_USD and -w_j for USD_BASE. Ranks are 1..9 with ties broken by order. Scale to sum|w| = 1.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-value-longterm-reversal-menkhoff-2016 --match yes` (or `--match no --note "..."`)
