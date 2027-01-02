# Mean-Reverting Statistical Arbitrage: WTI against Brent and Dubai (`crude-oil-stat-arb-fanelli-2024`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Mean-Reverting Statistical Arbitrage Strategies in Crude Oil Markets (Viviana Fanelli, 2024). https://doi.org/10.3390/risks12070106
- Found by: openalex (`doi:10.3390/risks12070106`); text used: full text (https://www.mdpi.com/2227-9091/12/7/106/pdf?version=1719305768), read in memory, references and proofs removed (6,098 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's only tested strategy trades the gap between WTI and a cointegration-weighted basket of Brent and Dubai crude, and we have no Dubai prices. Dropping Dubai would turn it into a different signal (a WTI-Brent spread), especially in the daily sample, where Dubai carries most of the weight.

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
      `python -m pipeline review crude-oil-stat-arb-fanelli-2024 --match yes` (or `--match no --note "..."`)
