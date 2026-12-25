# Short-Sale Constraints, Institutional Ownership and Overpriced Stocks (`shortsale-io-nagel-2005`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Short sales, institutional investors and the cross-section of stock returns (Stefan Nagel, 2005). https://doi.org/10.1016/j.jfineco.2004.08.008
- Found by: openalex (`doi:10.1016/j.jfineco.2004.08.008`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's signal is how return predictability differs with institutional ownership (adjusted for firm size), which requires 13F fund-holdings data that no free daily price series can approximate. Dropping it would leave a generic volatility or turnover sort, which is not this paper's strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review shortsale-io-nagel-2005 --match yes` (or `--match no --note "..."`)
