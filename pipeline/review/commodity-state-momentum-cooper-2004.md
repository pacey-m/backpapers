# Market-State Momentum in Commodity Futures (`commodity-state-momentum-cooper-2004`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Market States and Momentum (Michael J. Cooper, Roberto C. Gutierrez, Allaudeen Hameed, 2004). https://doi.org/10.1111/j.1540-6261.2004.00665.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2004.00665.x#market-state-momentum-in-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Market-state momentum in commodity futures: Monthly long-short momentum (top third against bottom third by past six-month return) across CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F, LE=F, HE=F, GF=F, KT=F, YO=F, CJ=F and TT=F. It is held only when an equal-weighted basket of these futures has a non-negative return over the past 24 months, and is flat otherwise.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The market-state filter on momentum can be computed from daily futures settlement prices alone. Applying it to 23 commodity futures uses different instruments from the main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample closes to calendar months (last valid value per month); the decision date is the current month-end, so its close is the latest month-end price. The 24-month state needs 25 month-end prices. Do not forward-fill a market that has no price in a month. Treat non-positive prices, or a ratio built on one, as missing. Break ranking ties by instrument order so the result is deterministic. Return explicit zeros (not 'no change') in the DOWN state. Make sure floating-point rounding does not push gross exposure above 2 (for example, scale by 0.99999 if needed).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-state-momentum-cooper-2004 --match yes` (or `--match no --note "..."`)
