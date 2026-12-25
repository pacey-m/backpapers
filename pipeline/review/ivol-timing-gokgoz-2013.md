# Market Timing with Average Idiosyncratic Volatility (`ivol-timing-gokgoz-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Does Idiosyncratic Volatility Matter in the Emerging Markets? Istanbul Stock Exchange Evidence (Fazıl Gökgöz, İpek Altıntaş, 2013). https://doi.org/10.1080/1331677x.2013.11517626
- Found by: openalex (`doi:10.1080/1331677x.2013.11517626`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract tests whether Campbell et al. style idiosyncratic volatility predicts future market returns, which gives a market-timing signal computable from daily stock prices. The paper finds no predictive power, so this is an out-of-sample check of the idea on S&P 500 stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns without forward-filling missing prices (pct_change with fill_method=None). Group by calendar month of the return date. The first month in the window is usually partial, so the 15-session minimum applies to it; a partial first month with at least 15 returns may be used. 'Every session of that month' means every return date of that month present in the data frame. Restrict the signal to member columns, excluding SPY. SPY is a traded instrument and all other columns get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ivol-timing-gokgoz-2013 --match yes` (or `--match no --note "..."`)
