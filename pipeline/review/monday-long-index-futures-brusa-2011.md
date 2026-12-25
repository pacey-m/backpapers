# Monday Hold in US Equity Index Futures (Reverse Weekend Effect) (`monday-long-index-futures-brusa-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Reverse weekend effect, trading volume, and illiquidity (Jorge Brusa, Rodrigo Hernández, Pu Liu, 2011). https://doi.org/10.1108/03074351111153212
- Found by: openalex (`doi:10.1108/03074351111153212#monday-long-on-equity-index-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Monday long on equity index futures: Long ES=F, NQ=F, RTY=F and YM=F in equal weights (total 1.0) from Friday close to Monday close, flat otherwise; decisions on Thursday (buy) and Friday (sell), daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's reverse weekend (positive Monday) effect can be traded as a Friday-close to Monday-close long position in the four equity-index futures, which are all available. I worked from the abstract only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The weights returned on a decision date apply from the next session's close. Return 0.25 per future only on decision dates whose next session is the last session before a weekend or holiday gap (next-next session more than 1 calendar day later), and 0 otherwise. Use the session calendar to detect this.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monday-long-index-futures-brusa-2011 --match yes` (or `--match no --note "..."`)
