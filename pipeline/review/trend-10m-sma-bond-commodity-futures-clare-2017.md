# 10-Month Trend Filter on Treasury and Commodity Futures (`trend-10m-sma-bond-commodity-futures-clare-2017`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Reducing Sequence Risk Using Trend Following and the CAPE Ratio (Andrew Clare, James Seaton, Peter N. Smith, Stephen Thomas, 2017). https://doi.org/10.2469/faj.v73.n4.5
- Found by: openalex (`doi:10.2469/faj.v73.n4.5#10-month-trend-filter-on-treasury-and-commodity-futures`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/17447/1/Reducing%20sequence%20risk%20-%20FINAL.pdf), read in memory
- One of several strategies in this paper: 10-month trend filter on Treasury and commodity futures: Hold each of ZN=F, ZB=F, CL=F, GC=F and HG=F long only when its month-end price is above its 10-month moving average, equal weight per slice, rebalanced monthly (the asset-class variant of the paper's filter).
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's 10-month moving-average trend filter can be applied directly to futures on Treasuries and commodities, giving an asset-class variant distinct from the S&P 500 main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes (last NYSE session of each month) from the history window. The first decision needs 10 month-end observations; hold cash until then. Compare the current close with the mean of the last 10 month-end closes, current month-end included. Back-adjusted prices can be non-positive for some contracts, so use only price relative to its average, not logs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review trend-10m-sma-bond-commodity-futures-clare-2017 --match yes` (or `--match no --note "..."`)
