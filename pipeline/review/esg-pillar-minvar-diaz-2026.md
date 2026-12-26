# Minimum-Variance Portfolios Screened on ESG Pillar Scores (`esg-pillar-minvar-diaz-2026`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: Downside risk mitigation in sustainable portfolios: The role of the environmental, social and governance pillars (Antonio Díaz, Carlos Esparcia, Enrique Jiménez-Rodríguez, Zechao Li, 2026). https://doi.org/10.1016/j.iref.2026.105978
- Found by: openalex (`doi:10.1016/j.iref.2026.105978`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1059056026010920/pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The stock selection rests on monthly company-level overall, Environmental, Social and Governance scores from OWL Analytics, which cannot be derived from prices. Off-the-shelf ESG ETFs blend the pillars and use other rating methods, so they would not test the paper's screen.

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
      `python -m pipeline review esg-pillar-minvar-diaz-2026 --match yes` (or `--match no --note "..."`)
