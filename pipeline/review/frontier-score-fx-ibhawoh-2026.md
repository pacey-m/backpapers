# Frontier Score Long-Short: Currencies, Stocks and Sovereign Bonds (`frontier-score-fx-ibhawoh-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Countries Are Not Risk Factors: Frontier Valuation Without a Country Premium (Ejiye Jimeta (E.J.) Ibhawoh, 2026). https://doi.org/10.5281/zenodo.25814427
- Found by: openalex (`doi:10.5281/zenodo.25814427`); text used: full text (https://zenodo.org/records/25814428/files/2026.12.30_Venoble_Countries-Are-Not-Risk-Factors_Final_v1.pdf), read in memory, references and proofs removed (12,374 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors rank countries on their own frontier score, built from World Bank, capital-control and sovereign-rating data that the engine does not have. Their markets (emerging and frontier currency forwards, frontier and emerging stocks, sovereign Eurobonds) are also out of reach, and G10 currencies alone would not be a frontier-versus-developed trade.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0293, annual vol: None
- Where: Section 6.1 and Exhibit 11, first row (official exit, pegs included), 'Frontier score sort' column: 2.93% per twelve months (t = 3.86), currencies, July 1998 to October 2025. No trading costs are mentioned for this portfolio, and the paper reports no Sharpe ratio.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review frontier-score-fx-ibhawoh-2026 --match yes` (or `--match no --note "..."`)
