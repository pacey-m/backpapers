# Cross-Sectional Factor Momentum with Style ETF Spreads (`factor-momentum-xs-etf-arnott-2023`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Factor Momentum (Robert D. mname Arnott, Vitali mname Kalesnik, Juhani T. Linnainmaa, 2023). https://doi.org/10.1093/rfs/hhad006
- Found by: openalex (`doi:10.1093/rfs/hhad006`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Cross-sectional factor momentum can be tested with long-short spreads of liquid factor and style ETFs, ranked on past returns. Only the abstract was available, so the details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Spread return uses simple trailing returns of each ETF over 252 sessions. Ties in rank get average ranks. Output weights per ETF after netting; the SPY weight is the sum of the offsetting legs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review factor-momentum-xs-etf-arnott-2023 --match yes` (or `--match no --note "..."`)
