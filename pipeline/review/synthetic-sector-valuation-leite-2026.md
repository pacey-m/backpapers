# Synthetic Sector Peer Groups for Statistical Relative Valuation (`synthetic-sector-valuation-leite-2026`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Synthetic Sector Classification for Statistical Relative Valuation (John Leite, 2026). https://doi.org/10.2139/ssrn.7676658
- Found by: ssrn (`doi:10.2139/ssrn.7676658`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The trading signal is the residual from regressions of financial multiples (P/E, P/B, PEG and others) on peer groups, which needs accounting and earnings-growth data that free daily prices cannot supply. Only the peer-group assignment from price similarity to sector SPDRs could be computed from prices, and that is not the trading signal.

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
      `python -m pipeline review synthetic-sector-valuation-leite-2026 --match yes` (or `--match no --note "..."`)
