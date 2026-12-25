# Commodity Futures 12-Month Trend, Long/Short (`commodity-futures-trend-brown-2025`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Optimal Use of Commodities across Different Portfolios (Rob Brown, 2025). https://doi.org/10.3905/jbis.2025.1.090
- Found by: openalex (`doi:10.3905/jbis.2025.1.090#commodity-futures-trend-selection`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity futures trend selection: The conventional use of commodities that the paper finds unhelpful, tested on futures: at each month-end, go long commodity futures (energy, metals, grains, livestock, e.g. CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F) with a positive 12-month return and short those with a negative one, in equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A 12-month long/short trend rule on individual commodity futures can be computed from daily settlement prices. It uses a different signal from the inflation-surprise rule covered by the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample each series to calendar-month last valid close. The decision date is the current month-end. Compare it with the value 12 rows earlier in the monthly series, which needs 13 monthly observations. Do not forward-fill a market across a whole missing month. Treat non-positive back-adjusted prices (possible around April 2020 in crude oil) as making that market ineligible for that decision. Markets with a zero return still count in N.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-futures-trend-brown-2025 --match yes` (or `--match no --note "..."`)
