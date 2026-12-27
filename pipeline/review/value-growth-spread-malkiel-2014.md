# Smart Beta Value Tilt: Long Value, Short Growth (`value-growth-spread-malkiel-2014`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Is Smart Beta Really Smart? (Burton Gordon Malkiel, 2014). https://doi.org/10.3905/jpm.2014.40.5.127
- Found by: openalex (`doi:10.3905/jpm.2014.40.5.127#value-tilt-smart-beta-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Value-tilt smart beta spread: Value weighting tested as a spread: long the Russell 1000 Value ETF (IWD) and short the Russell 1000 Growth ETF (IWF) in equal dollar amounts, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The assigned value-tilt spread needs only daily prices of two long-lived ETFs (IWD and IWF). It is a market-neutral long-short position, so its returns are distinct from holding the market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe is ["IWD", "IWF"], monthly. Return IWD = +1.0 and IWF = -1.0 on every month-end where both have a valid close; otherwise return zero weights. No lookback or warm-up is needed beyond one price.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review value-growth-spread-malkiel-2014 --match yes` (or `--match no --note "..."`)
