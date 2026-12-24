# ESG-Augmented Statistical Relative Valuation with Peer-Group Classification (`esg-relative-valuation-leite-2026`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Integrating ESG/CSR Metrics into Statistical Relative Valuation: Evidence from Quarterly Portfolio Simulations (John Leite, 2026). https://doi.org/10.2139/ssrn.7676700
- Found by: ssrn (`doi:10.2139/ssrn.7676700`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a regression of stock valuations on ESG/CSR scores, which are not available as free daily price data, and the abstract gives no price-only version of the rule.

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
      `python -m pipeline review esg-relative-valuation-leite-2026 --match yes` (or `--match no --note "..."`)
