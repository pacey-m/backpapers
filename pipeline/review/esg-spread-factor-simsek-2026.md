# High-Minus-Low ESG Portfolios in the G7 (`esg-spread-factor-simsek-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Sustainability in Asset Pricing: The Role of ESG Scores in G7 Economies (Oğuz Şimşek, Serkan Çankaya, 2026). https://doi.org/10.3390/ijfs14110312
- Found by: openalex (`doi:10.3390/ijfs14110312`); text used: full text (https://www.mdpi.com/2227-7072/14/11/312/pdf), read in memory, references and proofs removed (9,467 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's one tradable construction, a size-adjusted high-minus-low ESG portfolio in each G7 country, is sorted on Refinitiv firm-level ESG scores, which our price-only data does not hold. An ESG ETF or a price-based signal would be a different strategy.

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
      `python -m pipeline review esg-spread-factor-simsek-2026 --match yes` (or `--match no --note "..."`)
