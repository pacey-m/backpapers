# Trading Gradually Toward an Aim Portfolio with Frictions (`aim-portfolio-garleanu-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Dynamic portfolio choice with frictions (Nicolae Bogdan Garleanu, Lasse Heje Pedersen, 2016). https://doi.org/10.1016/j.jet.2016.06.001
- Found by: openalex (`doi:10.1016/j.jet.2016.06.001`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0022053116300382/pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper gives a usable trading rule for several return signals under trading costs: trade partway toward an aim portfolio that discounts fast-decaying signals. It can be tested on daily commodity futures, but the signals, markets and parameters are our assumptions because only the abstract was available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute signals and aim weights vectorised over the whole history window, then run the recursion over the last 150 sessions from x = 0; do not rely on current holdings. A market needs 500 valid daily returns up to day t to have an aim on day t; otherwise its aim is 0 and it is not counted in the divisor. This needs about 650 sessions, within the 700 available. If sigma is zero or NaN, set that market's aim to 0. Treat isolated missing returns as 0 once the market has started. Always return weights for all ten markets on every decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review aim-portfolio-garleanu-2016 --match yes` (or `--match no --note "..."`)
