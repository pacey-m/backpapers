# Media-Concern Timing of Chinese Real Estate Stocks (`media-concerns-realestate-boudt-2025`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: The performance of Chinese real estate firms: media concerns and special treatment status (Kris Boudt, Xianda Liang, 2026). https://doi.org/10.1080/13547860.2025.2584029
- Found by: openalex (`doi:10.1080/13547860.2025.2584029`); text used: full text (https://biblio.ugent.be/publication/01KA4QA040AP6K3QQCWA5TP09X/file/01M5Z125YRT9HRABWEG95XJQZ7.pdf), read in memory, references and proofs removed (9,926 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors state and test a monthly risk-on/risk-off rule, but both signals come from the text of four Chinese newspapers, and the asset traded is the CSI 300 Real Estate Index. We have neither the news data nor that market.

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
