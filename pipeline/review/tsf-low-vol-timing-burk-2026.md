# TSF-Timed Low Volatility Stock Portfolio (`tsf-low-vol-timing-burk-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Low Volatility Factor Timing:77% Win Rates During the 2023-2025 Bull Market (Kevin Burk, 2026). https://doi.org/10.5281/zenodo.21229899
- Found by: openalex (`doi:10.5281/zenodo.21229899`); text used: full text (https://zenodo.org/records/21229900/files/TSF_Low_Volatility_v1_11.pdf), read in memory, references and proofs removed (736 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's strategy times a low-volatility stock portfolio with proprietary TSF forecast bands, which cannot be computed from prices because the paper does not give the model. The untimed low-volatility portfolio appears only as the benchmark the timing is compared against, so it is not listed as a separate strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.29, annual return: 0.074, annual vol: None
- Where: Table 1, full sample 2006-2025, N100 TSF Baseline ci90 (CAGR 7.4%, Sharpe 0.23 for the untimed N100 portfolio); gross of transaction costs.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tsf-low-vol-timing-burk-2026 --match yes` (or `--match no --note "..."`)
