# Positive-Minus-Negative Operating Cash-Flow Factor in Indian Stocks (`cashflow-factor-india-khatri-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Asset Pricing Model: Empirical Investigation of the Indian Stock Market (U. Khatri, Nikunj Patel, 2026). https://doi.org/10.26794/258756712026306249-260
- Found by: openalex (`doi:10.26794/258756712026306249-260`); text used: full text (https://cyberleninka.ru/article/n/asset-pricing-model-empirical-investigation-of-the-indian-stock-market/pdf), read in memory, references and proofs removed (6,501 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's cash-flow factor is a long-short portfolio that sorts Indian companies by the sign of their operating cash flow. It needs company-level accounting data and an Indian stock universe, and our data has neither.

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
      `python -m pipeline review cashflow-factor-india-khatri-2026 --match yes` (or `--match no --note "..."`)
