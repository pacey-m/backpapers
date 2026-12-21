# Beta-Hedged Low Idiosyncratic Volatility Decile Spread (`ivol-decile-spy-hedged-drobetz-2025`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Estimating Stock Market Betas via Machine Learning (Wolfgang Drobetz, Fabian Hollstein, Tizian Otto, Marcel Prokopczuk, 2024). https://doi.org/10.1017/s0022109024000036
- Found by: openalex (`doi:10.1017/s0022109024000036#beta-hedged-low-idiosyncratic-volatility`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/5D19DD38014A2C23E677F85BE5E7148A/S0022109024000036a.pdf/div-class-title-estimating-stock-market-betas-via-machine-learning-div.pdf), read in memory
- One of several strategies in this paper: Beta-hedged low idiosyncratic volatility: Each month-end on S&P 500 members, compute idiosyncratic volatility as the standard deviation of daily residuals from the market model over the last 21 sessions. Go long the lowest decile and short the highest decile, and hedge with SPY using the estimated betas.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The beta-hedged low idiosyncratic volatility long-short strategy can be built from daily closes of S&P 500 members plus SPY, using rolling OLS betas in place of the paper's machine-learning betas.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Require at least 252 valid return observations per stock, otherwise skip it. Drop stocks with missing values in the last 21 sessions. Deciles by rank: n//10 stocks per leg (at least 1). SPY is hedge only and must not be ranked. Beta is OLS with intercept over 252 sessions; the residual for IVOL is r_i - beta*r_SPY over the last 21 sessions, standard deviation with ddof=1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ivol-decile-spy-hedged-drobetz-2025 --match yes` (or `--match no --note "..."`)
