# Downside Beta Long-Short Across Futures Markets (`downside-beta-futures-rashid-2015`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Downside risk analysis of returns on the Karachi Stock Exchange (Abdul Rashid, Faiza Hamid, 2015). https://doi.org/10.1108/mf-09-2014-0245
- Found by: openalex (`doi:10.1108/mf-09-2014-0245#downside-beta-across-futures-markets`); text used: abstract only (no open full text)
- One of several strategies in this paper: Downside beta across futures markets: Monthly, rank futures (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F) by their 252-day downside beta to ES=F returns. Go long the highest third and short the lowest third, equal-weighted.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The downside-beta ranking needs only daily futures prices, so it can be tested directly. It applies the signal across equity-index, Treasury, energy, metal, agricultural and currency futures, a different market from the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns per instrument from the back-adjusted price series; do not forward-fill missing prices into zero returns. Take the last 252 return rows of the history, then drop missing values pairwise with ES=F, and compute both means on that paired sample. ES=F has a downside beta of exactly 1 by construction. Break ties deterministically, for example with a stable sort in the universe order. On each monthly rebalance, set every instrument not in either leg to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review downside-beta-futures-rashid-2015 --match yes` (or `--match no --note "..."`)
