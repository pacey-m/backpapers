# Underperformance After Debt Offerings (`debt-issuance-spiess-1999`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: The long-run performance of stock returns following debt offerings (D. Katherine Spiess, J. F. Affleck‐Graves, 1999). https://doi.org/10.1016/s0304-405x(99)00031-8
- Found by: openalex (`doi:10.1016/s0304-405x(99)00031-8`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0304405X99000318/pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy depends on knowing which firms sold straight or convertible debt and when. That comes from new-issue databases or company accounting and filing data, and daily prices cannot reveal or approximate it.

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
      `python -m pipeline review debt-issuance-spiess-1999 --match yes` (or `--match no --note "..."`)
