# Media-Concern Early Warning for Chinese Real Estate (`media-concerns-realestate-boudt-2025`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: The performance of Chinese real estate firms: media concerns and special treatment status (Kris Boudt, Xianda Liang, 2025). https://doi.org/10.1080/13547860.2025.2584029
- Found by: openalex (`doi:10.1080/13547860.2025.2584029`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The risk-on/off signal is a news-based index of media concern about Chinese real estate, which cannot be built or reasonably approximated from free daily prices. A price-based timing rule would test a different idea from the paper's.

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
      `python -m pipeline review media-concerns-realestate-boudt-2025 --match yes` (or `--match no --note "..."`)
