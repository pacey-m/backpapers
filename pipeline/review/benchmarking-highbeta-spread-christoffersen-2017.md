# Benchmarking Demand for High Beta: Beta-Neutral Low-Minus-High Beta Spread (`benchmarking-highbeta-spread-christoffersen-2017`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: On the Demand for High-Beta Stocks: Evidence from Mutual Funds (Susan E. K. Christoffersen, Mikhail Simutin, 2017). https://doi.org/10.1093/rfs/hhx022
- Found by: openalex (`doi:10.1093/rfs/hhx022`); text used: abstract only (open-access PDF: HTTP 403 for https://research.cbs.dk/files/57299179/susan_e_k_christoffersen_et_al_on_the_demand_acceptedmanuscript.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract implies that benchmarked pension-managed funds overweight high-beta stocks, so those stocks are overpriced and low-beta stocks underpriced. A price-only beta-sorted, beta-neutral long-short on S&P 500 members tests this directly.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing prices in the 252-session window. SPY is a signal-only instrument and must have weight 0. If a leg has fewer than 5 stocks, hold cash. Guard against non-positive bL or bH, which cannot occur after shrinkage with a positive mean beta.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review benchmarking-highbeta-spread-christoffersen-2017 --match yes` (or `--match no --note "..."`)
