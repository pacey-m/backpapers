# Cross-Asset Exceedance Signals: Top-Quartile Concentration Across 61 Targets (`cpe-top-quartile-ramanathan-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: From Descriptive Atlas to Tradeable Signal: An Out-of-Sample Test of the Multi-Asset Conditional Exceedance Framework as a Portfolio Tilt Strategy (Arun Ramanathan, 2026). https://doi.org/10.5281/zenodo.20807268
- Found by: openalex (`doi:10.5281/zenodo.20807268#cross-sectional-top-quartile-exceedance-signal`); text used: full text (https://zenodo.org/records/20815386/files/CPE_Portfolio_Tilt_OOS_2025_final.pdf), read in memory, references and proofs removed (1,500 characters)
- One of several strategies in this paper: Cross-sectional top-quartile exceedance signal: Long only: on days when conditional exceedance signals fire, equal-weight the top quarter of targets by daily signal score among 61 episode-validated multi-asset targets, and otherwise hold all targets in equal weight; daily with a one-day lag (Section 17, Structure B).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The ranking depends on a 161-instrument universe, a list of 61 eligible targets and a whitelist of about 90 economically allowed predictor-target channels that the paper does not set out. It also relies on training history from well before our 2015 price start, so the authors' signal cannot be rebuilt.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.613, annual return: 0.2458, annual vol: 0.1442
- Where: Section 18.1, Table 13 (also Section 17.2): CPE cross-sectional top-quartile (Structure B), 2025 only (250 trading days), long-only, zero transaction costs and zero risk-free rate; return is the 2025 total.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cpe-top-quartile-ramanathan-2026 --match yes` (or `--match no --note "..."`)
