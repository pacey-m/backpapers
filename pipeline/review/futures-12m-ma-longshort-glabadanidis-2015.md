# 12-Month Moving Average Long/Short on Cross-Asset Futures (`futures-12m-ma-longshort-glabadanidis-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Market Timing With Moving Averages (Paskalis Glabadanidis, 2015). https://doi.org/10.1111/irfi.12052
- Found by: openalex (`doi:10.1111/irfi.12052#futures-12-month-ma-long-short`); text used: abstract only (no open full text)
- One of several strategies in this paper: Futures 12-month MA long/short: Monthly 12-month MA rule on futures across asset classes (ES=F, ZN=F, GC=F, CL=F, 6E=F, ZC=F), long when above the MA and short when below, equal risk slices.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a moving-average timing rule; applying it long/short on a basket of CME futures across asset classes is testable with daily futures prices and differs from the main entry's equity-portfolio setting.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Back-adjusted futures prices may be non-positive or have changing scale, so use cumulated returns for the MA comparison (compare current index to the mean of the 12 month-end index values). Month-end values are the last session of each calendar month. If fewer than 12 month-ends are available, hold no position for that market. Use the vol-scaled slice weights directly, with no renormalisation unless gross exceeds 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review futures-12m-ma-longshort-glabadanidis-2015 --match yes` (or `--match no --note "..."`)
