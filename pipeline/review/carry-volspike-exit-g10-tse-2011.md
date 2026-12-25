# G10 Carry Basket with Volatility-Spike Exit (`carry-volspike-exit-g10-tse-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The relationship between currency carry trades and U.S. stocks (Yiuman Tse, Lin Zhao, 2011). https://doi.org/10.1002/fut.20516
- Found by: openalex (`doi:10.1002/fut.20516`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper has no explicit trading rule. It does show that carry-trade and stock volatility cluster, with spillovers from stocks to carry trades and larger effects after negative shocks. We derive a testable G10 carry basket that goes flat when the basket's own volatility spikes, from the abstract only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use spot returns of each pair to build the historical basket return series with the currently selected long/short weights (constant weights over the lookback). If less than 270 days of history, skip the filter. Pair carry sign: positive pair rate difference means base currency has the higher rate.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-volspike-exit-g10-tse-2011 --match yes` (or `--match no --note "..."`)
