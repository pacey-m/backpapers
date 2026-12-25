# Prospectus Conservatism and Post-IPO Returns (`ipo-conservatism-ferris-2013`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: The Effect of Issuer Conservatism on IPO Pricing and Performance* (Stephen P. Ferris, Grace Qing Hao, Min‐Yu Liao, 2013). https://doi.org/10.1093/rof/rfs018
- Found by: openalex (`doi:10.1093/rof/rfs018`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal comes from textual analysis of IPO prospectuses, which free daily price data cannot provide or approximate. The paper does suggest a tradable return prediction for non-technology IPOs, so it is listed for reference.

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
      `python -m pipeline review ipo-conservatism-ferris-2013 --match yes` (or `--match no --note "..."`)
