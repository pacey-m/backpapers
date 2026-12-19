# G10 Currency 3-Month Momentum (Top 3 vs Bottom 3 against USD) (`g10-fx-3m-momentum-accominotti-2016`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: If You're So Smart: John Maynard Keynes and Currency Speculation in the Interwar Years (Olivier Accominotti, David Chambers, 2016). https://doi.org/10.1017/s0022050716000589
- Found by: openalex (`doi:10.1017/s0022050716000589#g10-currency-momentum`); text used: abstract only (open-access PDF unreadable or too short)
- One of several strategies in this paper: G10 currency momentum: Monthly, rank the nine G10 currencies versus USD by trailing 3-month return; long the top 3 and short the bottom 3 pairs, equal-weighted, using the ECB daily reference rates.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Cross-sectional 3-month momentum across the nine G10 currencies versus USD can be built directly with the engine's forex pairs. It is a different signal family from the paper's carry rule, so it is not a near-copy of the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 63-weekday return of each pair. For USD_X pairs, invert the sign when computing currency strength. Convert each currency's long/short decision into a pair weight sign: positive for BASE_USD longs and negative for USD_X longs, with the signs reversed for shorts. Ties are broken by pair order. Skip rebalancing if fewer than 64 observations are available.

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
      `python -m pipeline review g10-fx-3m-momentum-accominotti-2016 --match yes` (or `--match no --note "..."`)
