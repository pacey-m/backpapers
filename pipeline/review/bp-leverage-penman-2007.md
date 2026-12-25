# Book-to-Price Split into Enterprise Value and Leverage (`bp-leverage-penman-2007`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: The Book‐to‐Price Effect in Stock Returns: Accounting for Leverage (Stephen H. Penman, Scott Anthony Richardson, İrem Tuna, 2007). https://doi.org/10.1111/j.1475-679x.2007.00240.x
- Found by: openalex (`doi:10.1111/j.1475-679x.2007.00240.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signals split book-to-price into an operating part and a leverage part, which needs book equity, debt and cash for each firm. The engine has only prices, and no ETF or price-based proxy captures this split.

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
      `python -m pipeline review bp-leverage-penman-2007 --match yes` (or `--match no --note "..."`)
