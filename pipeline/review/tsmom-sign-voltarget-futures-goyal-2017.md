# Time-Series Momentum on Multi-Asset Futures (volatility-scaled, sign of 12-month return) (`tsmom-sign-voltarget-futures-goyal-2017`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Cross-Sectional and Time-Series Tests of Return Predictability: What Is the Difference? (Amit Goyal, Narasimhan Jegadeesh, 2017). https://doi.org/10.1093/rfs/hhx131
- Found by: openalex (`doi:10.1093/rfs/hhx131#time-series-momentum-same-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Time-series momentum, same futures: Go long each futures market if its past 12-month return is positive, otherwise short, with volatility-scaled weights (about 10% target per market, gross capped at 2), rebalanced monthly; the paper's TS counterpart to the CS strategy.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The time-series momentum counterpart to the paper's cross-sectional strategy can be built from CME futures settlement prices across asset classes. The flagged NG=F is replaced by HO=F, and the CME look-alike softs contract KT=F, which is likely affected by the same stop in trading, is replaced by ZM=F.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns from the back-adjusted series as pct_change, and avoid price-level ratios if prices can be near zero or negative. Drop markets lacking enough history at a given date and use the remaining ones. Scale to the gross cap of 2 only after capping each weight at 0.5. Expect gross exposure to be roughly 2 with 20 markets, so the cap will often bind.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tsmom-sign-voltarget-futures-goyal-2017 --match yes` (or `--match no --note "..."`)
