# 1%-Band Price vs 50-Day MA Long/Short on Multi-Asset Futures (`ma-band-futures-masry-2017`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: The Impact of Technical Analysis on Stock Returns in an Emerging Capital Markets (ECM’s) Country: Theoretical and Empirical Study (Mohamed Masry, 2017). https://doi.org/10.5539/ijef.v9n3p91
- Found by: openalex (`doi:10.5539/ijef.v9n3p91#ma-band-rule-on-index-and-commodity-futures`); text used: open-access PDF (http://www.ccsenet.org/journal/index.php/ijef/article/download/65493/35952), read in memory
- One of several strategies in this paper: MA band rule on index and commodity futures: Apply the 1-day vs 50-day moving-average rule with a 1% band to futures (ES, NQ, ZN, GC, CL, 6E), going long above the band and short below it. Daily rebalancing, equal weights.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's 1-day vs 50-day moving-average rule with a 1% band uses only closing prices, so it can be applied directly to a basket of CME futures across equity indices, bonds, gold, oil and the euro.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep a persistent per-future state (+1/0/-1) across calls; on days with no signal for a future keep its previous state. Recompute from the 700-session window if the state is not stored: scan history day by day applying the same rule to rebuild the state. Guard against non-positive MA or prices (e.g. CL in 2020 on adjusted series): if MA50 <= 0 or P <= 0, treat the signal as none.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-band-futures-masry-2017 --match yes` (or `--match no --note "..."`)
