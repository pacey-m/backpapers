# End-to-End Minimum-Variance Portfolios with a Covariance Network Trained Without Short-Sale Constraints (`e2e-minvar-constraints-abouhamad-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: Does End-to-End Portfolio Optimization Always Need Constrained Decision-Focused Learning? (Christian Abou Hamad, Dorian Delacour, Theodore Gourgues-Nassans, Carl Handouka, Lucien Pena, Christian Bongiorno, 2026). https://arxiv.org/abs/2612.02021
- Found by: arxiv (`arxiv:2612.02021`); text used: arXiv HTML (https://arxiv.org/html/2612.02021)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's strategy is a weekly minimum-variance portfolio of the 1,000 largest US stocks, built from a covariance forecast made by a neural network (RIEnet). That network is retrained every year on an expanding sample starting in 1990 and reads 1,200-session return windows. The engine cannot supply that training history, that window length or a trained model, and the paper's real contribution is about how to train the network rather than a return-seeking signal.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: 0.0816
- Where: Table 1, 'LS training' row, 'LS evaluation' column: annualized realized risk of the long-short minimum-variance portfolio built from the budget-only-trained network, 1,322 five-day windows, 2000-2025, no costs. Long-only evaluation of the same network: 10.45%. No Sharpe ratio or return is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review e2e-minvar-constraints-abouhamad-2026 --match yes` (or `--match no --note "..."`)
