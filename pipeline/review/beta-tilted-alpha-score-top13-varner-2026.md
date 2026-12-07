# Beta-Tilted Single-Index Score: Top-13 S&P 500 Stocks (`beta-tilted-alpha-score-top13-varner-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Interpretable Allocation and Model-Predictive Rebalancing of Equity Portfolios, Tested on Real and Synthetic Markets (Jeffrey D. Varner, 2026). https://arxiv.org/abs/2611.03022
- Found by: arxiv (`arxiv:2611.03022`); text used: arXiv HTML (https://arxiv.org/html/2611.03022), cut to the first 200,000 of 211,600 characters
- Model: claude-opus-5-5
- Decision: replicate. The paper's main repeatable selection rule picks the 13 stocks with the highest score. The score combines a single-index (alpha, beta) fit against SPY with a market-direction state from SPY moving averages, so it needs only daily prices of S&P 500 stocks and SPY. The model-predictive re-planning triggers and the conic utility solver are simplified to monthly rebalancing with closed-form capped weights.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: No Sharpe ratio is tabulated for this specification. Table 2 (real data, hedge off) reports a median terminal wealth ratio of 1.520 for global gamma, K=13, Cobb-Douglas, over 2025-01-02 to 2026-09-04, against 1.317 for SPY.

## Notes from extraction to coding
- Use about 300 sessions of history per decision; the EMAs of SPY use the full window passed in (up to about 700 sessions), with adjust=False.
- EWLS: weighted means mx = sum(w*x)/sum(w) and my likewise. Then beta = sum(w*(x-mx)*(y-my)) / sum(w*(x-mx)^2) and alpha = my - beta*mx, all in annualised growth units (x = 252*ln return). The signal gM is also in those units, so alpha + beta*gM is per year, as in the paper.
- tanh of the per-year number is taken as a plain number, so typical values of 0.1-0.5 map to similar gamma values.
- When xi is negative, max(|beta|,0.1)^xi rewards high-beta names; this is intended.
- Skip stocks with any NaN in the trailing 253 closes.
- The residual covariance uses the same alpha/beta (converted to daily: alpha/252, beta unchanged) applied to daily log returns. Add 1e-10 to the diagonal for stability.
- At the first decision, if SPY history is shorter than 253 sessions, return all cash.
- SPY weight must always be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review beta-tilted-alpha-score-top13-varner-2026 --match yes` (or `--match no --note "..."`)
