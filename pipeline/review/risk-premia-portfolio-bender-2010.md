# Equal-Weighted Portfolio of Style and Asset-Class Risk Premia (ETF Spreads) (`risk-premia-portfolio-bender-2010`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Portfolio of Risk Premia: A New Approach to Diversification (Jennifer Bender, Remy Briand, Frank Nielsen, Dan Stefek, 2010). https://doi.org/10.3905/jpm.2010.36.2.017
- Found by: openalex (`doi:10.3905/jpm.2010.36.2.017`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract alone, the rule is an equal-weighted allocation across about 11 style and strategy risk premia. This can be approximated with equal-weighted long-short ETF spreads rebalanced monthly. The approach is low-confidence because it is built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static target weights each month-end; net the weights per ticker. Expected net weights: IWD +0.1, IWF -0.1, IWM +0.1, MTUM +0.1, USMV +0.1, HYG +0.1, IEF -0.1, TLT +0.1, VNQ +0.1, DBC +0.1, SPY -0.4, SHY -0.2 (SHY is long in the term spread's short leg, so it nets: -0.1 term, -0.1 commodity = -0.2). Gross is 1.6.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review risk-premia-portfolio-bender-2010 --match yes` (or `--match no --note "..."`)
