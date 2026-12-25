# Tactical Value-Momentum-Cash Rotation with Weighted Least Squares Forecasts (`style-rotation-hsieh-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Application Of Tactical Style Allocation For Global Equity Portfolios (Heng-Hsing Hsieh, Kathleen Hodnett, Paul Van Rensburg, 2012). https://doi.org/10.19030/iber.v11i7.7061
- Found by: openalex (`doi:10.19030/iber.v11i7.7061`); text used: abstract only (open-access PDF: HTTP 301 for https://clutejournals.com/index.php/IBER/article/download/7061/7135)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea of rotating monthly between global value, global momentum and cash using weighted least squares forecasts can be tested with value and momentum ETFs. Only the abstract is available, so the forecasting and optimisation details are assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes: resample the daily prices to the last available session of each month, including the decision date's month. Drop months where any of the four ETFs is missing (IVLU starts mid-2015; do not use its partial first month). A pair (x(t), y(t)) needs returns for months t-2 to t+1, and the newest usable pair has t+1 equal to the decision month. For the grid, loop over integers i, j from 0 to 100 with i + j <= 100 to avoid floating-point issues. On ties, choose the smallest total invested weight, then the smaller value weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review style-rotation-hsieh-2012 --match yes` (or `--match no --note "..."`)
