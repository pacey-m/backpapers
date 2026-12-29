# Crypto Delisting Announcement Short Drift (`delisting-short-drift-erden-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Execution-Feasibility Leakage in Automated Backtests: A Crypto Delisting-Drift Case Study (Alperen Uğur Erden, 2026). https://doi.org/10.5281/zenodo.24948057
- Found by: openalex (`doi:10.5281/zenodo.24948057`); text used: full text (https://zenodo.org/records/24948058/files/feasibility-leakage.pdf), read in memory, references and proofs removed (3,113 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's strategy is triggered by the timestamp of exchange delisting announcements and traded intraday on the perpetual futures of small, often delisted tokens. Our data holds neither the announcements nor those contracts, and a price-based substitute signal would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.42, annual return: None, annual vol: None
- Where: Section 1, p. 2, and Conclusion: net Sharpe of the 48 h short measured on SPOT prices by the author's production screen, which the paper says cannot be recomputed from its data package and could not be traded. No Sharpe is given for the 48 h version on perpetuals; there the mean net return is +2.33% per event with t = 0.68 (Section 4, Gate 4).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review delisting-short-drift-erden-2026 --match yes` (or `--match no --note "..."`)
