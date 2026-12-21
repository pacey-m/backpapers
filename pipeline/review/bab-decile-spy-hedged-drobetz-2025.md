# Beta-Hedged Betting-Against-Beta on S&P 500 Members (`bab-decile-spy-hedged-drobetz-2025`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Estimating Stock Market Betas via Machine Learning (Wolfgang Drobetz, Fabian Hollstein, Tizian Otto, Marcel Prokopczuk, 2024). https://doi.org/10.1017/s0022109024000036
- Found by: openalex (`doi:10.1017/s0022109024000036#beta-hedged-betting-against-beta`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/5D19DD38014A2C23E677F85BE5E7148A/S0022109024000036a.pdf/div-class-title-estimating-stock-market-betas-via-machine-learning-div.pdf), read in memory
- One of several strategies in this paper: Beta-hedged betting-against-beta: Each month-end on S&P 500 members, estimate betas as above, go long the lowest-beta decile and short the highest-beta decile, and hedge residual beta with SPY.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The beta-hedged betting-against-beta long-short on S&P 500 members can be built from daily prices alone, using a simple shrunk rolling-beta estimate in place of the paper's machine-learning forecasts. It differs from the existing momentum-hedged entry and from the other beta-sorted entries by its signal (beta decile) and its SPY hedge.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Paper reports only CAPM/FF5 alphas for the BAB portfolio (e.g. FF5 alpha 7.81% for random forest), not a Sharpe ratio.

## Notes from extraction to coding
The beta shrinkage rule is: pred = 0.67 * (0.5*beta_1y + 0.5*beta_3m) + 0.33. Ignore the duplicated, unsimplified expression in the rules list. Drop stocks with missing returns in the last 252 sessions. Use returns up to and including the decision date. Short leg gets more beta, so net beta is negative and the SPY hedge is a long position; clip it to [-0.5, 0.5].

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bab-decile-spy-hedged-drobetz-2025 --match yes` (or `--match no --note "..."`)
