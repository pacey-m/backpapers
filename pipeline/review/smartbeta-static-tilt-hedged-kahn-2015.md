# Static Smart-Beta Factor ETF Basket Hedged Against the Market (`smartbeta-static-tilt-hedged-kahn-2015`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Smart Beta: The Owner’s Manual (Ronald N. Kahn, Michael L. Lemmon, 2015). https://doi.org/10.3905/jpm.2015.41.2.076
- Found by: openalex (`doi:10.3905/jpm.2015.41.2.076`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes smart-beta factor exposures and factor timing rather than one rule, so I implemented the static smart-beta tilt as a market-hedged spread of factor ETFs against SPY, with every detail assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are fixed at +0.25 for each of MTUM, QUAL, USMV and VLUE and -1.0 for SPY. Rebalance monthly. Sum of absolute weights is 2.0, which is the allowed limit.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review smartbeta-static-tilt-hedged-kahn-2015 --match yes` (or `--match no --note "..."`)
