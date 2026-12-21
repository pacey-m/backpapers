# December-January Long on US Equity Index Futures (`dec-jan-long-us-index-futures-friday-2015`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Seasonality in the Thai Stock Index (Haven Swint Friday, Nhieu Bo, 2015). https://doi.org/10.21102/gefj.2015.03.81.08
- Found by: openalex (`doi:10.21102/gefj.2015.03.81.08#december-january-long-on-equity-index-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: December-January long on equity index futures: Hold long ES=F, NQ=F and RTY=F in equal weight from the end of November to the end of January and stay flat otherwise, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes higher December and January returns in Thai indices. Thai data is not available, so the rule is applied to US equity index futures (ES, NQ, RTY) as a different market from the main entry, which uses a Thai ETF.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On the last session of November and December, go long 1/3 each. On the last session of January and all other months, go to 0. Weights are notional exposure.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dec-jan-long-us-index-futures-friday-2015 --match yes` (or `--match no --note "..."`)
