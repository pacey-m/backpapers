# Long Market, Short Live Smart Beta ETF Basket (`smart-beta-mirage-spread-huang-2024`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The Smart Beta Mirage (Shiyang Huang, Yang Song, Hong Xiang, 2024). https://doi.org/10.1017/s0022109023000674
- Found by: openalex (`doi:10.1017/s0022109023000674`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/35CA1CEA091A485DDA960BB2D9930BC9/S0022109023000674a.pdf/div-class-title-the-smart-beta-mirage-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is an empirical study, not a trading rule, but its finding (smart beta products trail the broad market once they are investable) implies a tradable spread: long the market, short a basket of live smart beta ETFs. This can be tested with free daily ETF prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static weights rebalanced monthly: SPY +0.5; each of the 7 smart beta ETFs -0.5/7. No signal and no warm-up beyond data availability. Gross exposure is 1.0, under the limit of 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review smart-beta-mirage-spread-huang-2024 --match yes` (or `--match no --note "..."`)
