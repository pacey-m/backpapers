# Delayed Re-opening of a Uniswap v3 Liquidity Range (`delayed-reopen-kasadzhyk-2026`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: One Backtest Is Not Enough: Regime Switching, Passive Ranges and Delayed Re-opening in Uniswap v3, 2021-2026 (Illia Kasadzhyk, 2026). https://doi.org/10.5281/zenodo.25791711
- Found by: openalex (`doi:10.5281/zenodo.25791711`); text used: full text (https://zenodo.org/records/25791712/files/Kasadzhyk_One-Backtest-Is-Not-Enough_2026-12-30.pdf), read in memory, references and proofs removed (4,011 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's strategies provide liquidity in Uniswap v3 pools, and their returns depend on pool swap volume, active liquidity and fees, none of which our price data holds. Trading ETH-USD in their place would be a different strategy that the author does not propose.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.28, annual return: -0.099, annual vol: None
- Where: Section 8.2 and Table 7: 60-minute waiting rule, half-width 0.2, main 0.05% Ethereum pool, full history May 2021 to September 2026, prices as recorded, zero risk-free rate. The Sharpe ratio is given in the text of Section 8.2 and the return in Table 7.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review delayed-reopen-kasadzhyk-2026 --match yes` (or `--match no --note "..."`)
