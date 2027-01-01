# Currency Long-Short Sorted on a Country Frontier Score (`frontier-score-fx-ibhawoh-2026`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Countries Are Not Risk Factors: Frontier Valuation Without a Country Premium (Ejiye Jimeta (E.J.) Ibhawoh, 2026). https://doi.org/10.5281/zenodo.25814427
- Found by: openalex (`doi:10.5281/zenodo.25814427`); text used: full text (https://zenodo.org/records/25814428/files/2026.12.30_Venoble_Countries-Are-Not-Risk-Factors_Online-Appendix_v1.pdf), read in memory, references and proofs removed (1,787 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper sorts currencies, stocks and sovereign bonds on a country 'frontier score' built from World Bank, governance, rating, capital-control and market-depth data, which our price data cannot reproduce. Its currency sort also depends on many frontier and emerging-market forwards that are not available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0293, annual vol: None
- Where: Online Appendix, Section D.4, p. 13: score-sorted currency long-short on the full score, 2.93% per twelve months (t = 3.86). No Sharpe ratio is reported in the appendix or the abstract.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review frontier-score-fx-ibhawoh-2026 --match yes` (or `--match no --note "..."`)
