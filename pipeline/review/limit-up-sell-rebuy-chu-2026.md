# Selling and Buying Back After a Limit-Up in China's A-Shares (`limit-up-sell-rebuy-chu-2026`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Should You Sell and Buy Back After a Limit-Up? Trading Costs and Re-entry Risk in China's A-Share Market (Xiaoman Chu, 2026). https://doi.org/10.5281/zenodo.25786348
- Found by: openalex (`doi:10.5281/zenodo.25786348`); text used: full text (https://zenodo.org/records/25786349/files/LimitUp_v4.2.pdf), read in memory, references and proofs removed (2,626 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests selling and buying back Chinese main-board stocks after a limit-up close. This needs individual A-share opening and closing auction prices and daily price limits, which our data does not include, and no ETF or US stock proxy has the same signal.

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
      `python -m pipeline review limit-up-sell-rebuy-chu-2026 --match yes` (or `--match no --note "..."`)
