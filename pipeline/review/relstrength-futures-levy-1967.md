# Levy Relative Strength Across Futures Markets (`relstrength-futures-levy-1967`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: RELATIVE STRENGTH AS A CRITERION FOR INVESTMENT SELECTION (Robert A. Levy, 1967). https://doi.org/10.1111/j.1540-6261.1967.tb00295.x
- Found by: openalex (`doi:10.2307/2326004#levy-relative-strength-on-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Levy relative strength on futures: Weekly, rank futures across asset classes (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F) by the current back-adjusted price over its 27-week average. Go long the strongest and short the weakest, with a wide rank band before exiting.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Levy's price-to-27-week-average ranking needs only closing prices and can be applied to the listed futures. A long-short book across asset classes gives returns distinct from an individual-stock version of the rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly closes are the last available close in each calendar week of the history window, including the current decision date. Determine which markets are currently held long or short from the engine's position information (sign of the holding), so the rank band is path dependent. If the engine does not expose holdings, rebuild them deterministically by replaying the weekly rule over the available history, starting from the first week with 27 weekly closes. Return the full target weights every week, with zero for markets not held. A market with a missing current close is not ranked, and any position in it is closed. A market cannot be both long and short, which holds automatically with N >= 12 because a held long has rank <= N/2 and a held short has rank > N/2 (for odd N the middle rank is excluded from both).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review relstrength-futures-levy-1967 --match yes` (or `--match no --note "..."`)
