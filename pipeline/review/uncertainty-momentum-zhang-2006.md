# Momentum in High-Uncertainty Stocks (`uncertainty-momentum-zhang-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Information Uncertainty and Stock Returns (Frank Zhang, 2006). https://doi.org/10.1111/j.1540-6261.2006.00831.x
- Found by: openalex (`doi:10.2139/ssrn.535783`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's core idea, that price momentum is stronger among stocks with high information uncertainty, can be tested with daily prices because one standard uncertainty proxy, stock return volatility, needs only prices. It is run as a long-short momentum spread among the most volatile S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last session of each calendar month in the history window; the decision date is month-end t. About 260 sessions of history are enough. Do not forward-fill over missing data to make a stock eligible; a week's close is the close on that week's last session. SPY may also appear among the columns alongside members: exclude it from ranking. With about 500 eligible stocks, expect about 100 in the volatile group and about 20 per side. Keep the gross exposure at or just under 2 to avoid floating-point breaches of the limit.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review uncertainty-momentum-zhang-2006 --match yes` (or `--match no --note "..."`)
