# Purchasing Power Parity Currency Value against the Yuan (`ppp-value-shen-2023`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Trading Strategy–Purchasing Power Parity (Huichuan Shen, Xingjian Zheng, Minqi Yin, Xiai Peng, Zimo Liu, 2023). https://doi.org/10.54254/2754-1169/15/20230865
- Found by: openalex (`doi:10.54254/2754-1169/15/20230865`); text used: full text (https://aemps.ewaoa.com/article/view/3230.pdf), read in memory, references and proofs removed (689 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and backtests a currency value strategy, but its signal needs purchasing power parity levels and inflation rates, which are macro series the engine does not have. A price-only value proxy would be a different signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.417258, annual return: 0.0181, annual vol: 0.0428
- Where: Table 1 and Section 4.6: in-sample backtest (2010-2018) of the monthly long-short PPP strategy. The out-of-sample run (2019-2021, Table 2) reports a Sharpe ratio of -0.1996 and an annualised return of -0.66%. The 0.36 Sharpe in Section 1 is the authors' prior expectation, not a result.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ppp-value-shen-2023 --match yes` (or `--match no --note "..."`)
