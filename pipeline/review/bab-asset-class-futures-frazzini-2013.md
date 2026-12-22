# Betting Against Beta across Asset-Class Futures (`bab-asset-class-futures-frazzini-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Betting against beta (Andrea Frazzini, Lasse Heje Pedersen, 2013). https://doi.org/10.1016/j.jfineco.2013.10.005
- Found by: openalex (`doi:10.1016/j.jfineco.2013.10.005#bab-across-asset-class-futures`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0304405X13002675/pdf)
- One of several strategies in this paper: BAB across asset-class futures: Rank futures (equity indices, Treasuries, energy, metals, grains, currencies) by shrunk beta to a global risk-weighted basket. Go long low beta and short high beta, with each leg scaled to the same beta. Monthly rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The BAB idea (long leveraged low-beta, short high-beta, beta-neutral) can be tested on CME futures across asset classes with daily prices, which is distinct from the equity-based main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are notional exposure. Use only returns, not price levels. If fewer than 8 instruments are valid, hold the previous positions. The gross cap of 2 will often bind since 1/beta scaling of the low leg is large; scale proportionally. Rank ties broken by order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bab-asset-class-futures-frazzini-2013 --match yes` (or `--match no --note "..."`)
