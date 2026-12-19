# 200-Day Moving-Average Long/Short Rule on Multi-Asset Futures (`ma200-longshort-multiasset-futures-dichtl-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Investing in the S&P 500 index: Can anything beat the buy‐and‐hold strategy? (Hubert Dichtl, 2019). https://doi.org/10.1002/rfe.1078
- Found by: openalex (`doi:10.1002/rfe.1078#ma-trend-rule-on-multi-asset-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: MA trend rule on multi-asset futures: Long/short 200-day moving-average rule on ZN=F, GC=F, CL=F, 6E=F and ES=F, equal weight, daily rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says technical indicators such as moving averages are the rules that dominate buy-and-hold. Applying a long/short 200-day MA rule to a basket of futures across asset classes is testable with CME daily settlement prices and differs from the main S&P 500-only entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the back-adjusted futures close series. Weights are +/-0.20 per market, sign by close versus the 200-day SMA. A close exactly equal to the SMA gets weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma200-longshort-multiasset-futures-dichtl-2019 --match yes` (or `--match no --note "..."`)
