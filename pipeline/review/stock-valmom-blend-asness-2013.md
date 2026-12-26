# Value and Momentum Blend in S&P 500 Stocks (`stock-valmom-blend-asness-2013`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Value and Momentum Everywhere (Clifford S. Asness, Tobias J. Moskowitz, Lasse Heje Pedersen, 2013). https://doi.org/10.1111/jofi.12021
- Found by: openalex (`doi:10.1111/jofi.12021#s-p-500-stock-value-momentum-blend`); text used: abstract only (no open full text)
- One of several strategies in this paper: S&P 500 stock value-momentum blend: Monthly long-short on S&P 500 members: 50/50 rank blend of 12-1 momentum and long-term reversal (about 650 sessions back to 126 back), top decile long and bottom decile short, dollar-neutral.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A blend of stock momentum and a price-based value measure can be computed from daily closes of point-in-time S&P 500 members. It works on individual stocks, so it is distinct from the paper's main cross-asset entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
P(k) is the close k rows before the last row of the price window, so at least 501 rows are needed; with prices from 2016 the first decision is around the end of 2017. Do not forward-fill over missing closes to make a stock eligible. Use only the members on the decision date. Percentile ranks use pandas rank(pct=True) on eligible stocks only. The long and short sets cannot overlap because n is a tenth of the eligible count. If there is not enough history, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review stock-valmom-blend-asness-2013 --match yes` (or `--match no --note "..."`)
