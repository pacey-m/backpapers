# Cross-Asset Futures Momentum and Carry Premia (`futures-mom-carry-premia-scott-2017`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: A Wealth Management Perspective on Factor Premia and the Value of Downside Protection (Louis O. Scott, Stefano M. F. G. Cavaglia, 2017). https://doi.org/10.3905/jpm.2017.43.3.033
- Found by: openalex (`doi:10.3905/jpm.2017.43.3.033#cross-asset-futures-style-premia`); text used: abstract only (no open full text)
- One of several strategies in this paper: Cross-asset futures style premia: An equal-weighted mix of long-short momentum (12-month return) and carry (roll yield) premia across equity index, Treasury, energy, metal, grain, livestock and currency futures, rebalanced monthly. It applies the paper's constant premia allocation to other asset classes.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The assigned variant, long-short momentum and carry premia across futures, needs only futures settlement prices and roll yields, which the engine provides. It differs from the equity-based main entry in both instruments and construction, although the paper's details had to be assumed from the abstract.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last available close in each calendar month of the history passed in; the decision date is the latest one, and momentum compares it with the entry 12 positions earlier. Compute daily returns with pct_change without forward-filling across long gaps. For the sleeve volatility, use the last 252 rows of returns of the futures in that sleeve and treat isolated missing returns as 0. If a sleeve's volatility is zero or NaN, leave the sleeve empty. Return 0 for every future without a position. Only the latest roll yield is needed. Back-adjusted prices are used only through ratios and returns.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-mom-carry-premia-scott-2017 --match yes` (or `--match no --note "..."`)
