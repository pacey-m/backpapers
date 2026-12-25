# 52-Week High Momentum Across Futures Markets (`high52-futures-george-2004`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The 52‐Week High and Momentum Investing (THOMAS J. GEORGE, Chuan-Yang Hwang, 2004). https://doi.org/10.1111/j.1540-6261.2004.00695.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2004.00695.x#52-week-high-across-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: 52-week high across futures: Monthly, rank commodity, Treasury, equity-index and currency futures (CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, ZN=F, ZB=F, ES=F, NQ=F, 6E=F, 6J=F, 6B=F, 6A=F and similar) by the latest back-adjusted price divided by its 252-session high. Go long the nearest third and short the furthest third, with positions scaled by inverse volatility.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The 52-week-high signal needs only daily closes, so it can be applied cross-sectionally to CME futures. This gives a different market set from the individual-stock version covered by the other entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
To compute nearness, you may build a cumulative return index from daily simple returns, or take the ratio of the back-adjusted closes directly. Count the 252 sessions on the common NYSE session index after forward-filling at most 5 missing days. Skip a market whose 60-session volatility is zero or NaN before ranking. Month-end decisions always return a full weight vector, with zeros for unselected markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review high52-futures-george-2004 --match yes` (or `--match no --note "..."`)
