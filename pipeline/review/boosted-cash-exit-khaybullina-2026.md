# Boosted-Tree Cash Exit on Country ETF Trend (`boosted-cash-exit-khaybullina-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Machine Learning and Dynamic Risk Allocation in Trend Following (Alina Khaybullina, 2026). https://doi.org/10.5281/zenodo.22646643
- Found by: openalex (`doi:10.5281/zenodo.22646643#boosted-tree-cash-exit-overlay-on-country-etf-trend`); text used: full text (https://zenodo.org/records/22646644/files/Machine_Learning_Dynamic_Risk_Allocation_Alina_Khaybullina.pdf), read in memory, references and proofs removed (1,789 characters)
- One of several strategies in this paper: Boosted-tree cash-exit overlay on country ETF trend: The paper's headline strategy: the same monthly trend sleeves on the eight country ETFs, each moved to cash when a histogram gradient-boosted classifier, refit annually, puts the probability of underperforming cash next month at or above a fixed threshold. The numerical features, hyperparameters and threshold are not published.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The overlay's signal is the output of a boosted-tree classifier whose numerical features, hyperparameters and decision threshold the author keeps unpublished. Building it would mean inventing the model, which would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.519, annual return: 0.04714, annual vol: 0.0489
- Where: Table 1 (Section 5.1), 'Selected boosted overlay', 2016-2025 chronological evaluation, net of 3 bp one-way trading costs; Sharpe is computed on monthly returns above cash, and the annual return is CAGR including interest earned on cash.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review boosted-cash-exit-khaybullina-2026 --match yes` (or `--match no --note "..."`)
