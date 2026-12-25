# Idiosyncratic Volatility Timing in Commodity Futures (`ivol-timing-commodity-gokgoz-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Does Idiosyncratic Volatility Matter in the Emerging Markets? Istanbul Stock Exchange Evidence (Fazıl Gökgöz, İpek Altıntaş, 2013). https://doi.org/10.1080/1331677x.2013.11517626
- Found by: openalex (`doi:10.1080/1331677x.2013.11517626#idiosyncratic-volatility-timing-in-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Idiosyncratic volatility timing in commodity futures: Monthly, measure the average variance of each commodity future's daily return around the equal-weighted commodity return (CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, KT=F, YO=F). Go long the equal-weighted commodity basket when it is above its 24-month median and short when below.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The requested idiosyncratic-volatility timing rule needs only daily returns of commodity futures, which the engine has. It uses a different market and signal from an equity entry, and applying it to commodities is our own extension of an abstract-only paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group daily returns by calendar month over the price window. The decision date is the last session of its month, so the current month is complete. Do not forward-fill prices before computing returns in a way that creates artificial zero returns: a missing price gives a missing return, and the next return is measured from the last valid close. If a back-adjusted price is zero or negative (possible around April 2020 in CL=F), treat the affected returns as missing. Drop the first, possibly partial, month of the price window before taking the last 24 monthly values. The 700-session window is enough for 24 full months.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ivol-timing-commodity-gokgoz-2013 --match yes` (or `--match no --note "..."`)
