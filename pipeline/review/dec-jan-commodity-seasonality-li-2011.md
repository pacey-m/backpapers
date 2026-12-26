# December-January Dollar Seasonality in Commodity Futures (`dec-jan-commodity-seasonality-li-2011`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Monthly seasonality in currency returns: 1972-2010 (Bin Li, Benjamín Liu, Robert J. Bianchi, Jen‐Je Su, 2011). http://hdl.handle.net/10072/42725
- Found by: openalex (`title:monthly seasonality in currency returns 1972 2010#december-january-dollar-seasonality-in-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: December-January dollar seasonality in commodity futures: Apply the same calendar rule to dollar-priced commodity futures (GC=F, SI=F, HG=F, PL=F, CL=F, HO=F, ZC=F, ZS=F): equal-weight long in December, short in January, flat otherwise, with daily rebalancing only at the switch dates.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The December-up, January-down calendar rule can be applied directly to dollar-priced commodity futures with daily settlement data. It trades a different asset class from the main currency entry, so its returns should differ.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the desired state from the decision date alone, using calendar arithmetic. Do not look for later rows in the price history. Remaining days are the weekdays strictly after d in the same calendar month, minus Thanksgiving if d is in November and Thanksgiving is after d. 'At or past the switch session' means remaining <= 1. No other holiday affects the last two sessions of November, December or January. State: month 11 gives +1 if remaining <= 1, else 0. Month 12 gives -1 if remaining <= 1, else +1. Month 1 gives 0 if remaining <= 1, else -1. All other months give 0.

Compare the state with the sign of the current holdings. This also lets the first call of a backtest enter the correct position if it falls inside a holding window. If an instrument has no price on a switch date, give it zero weight and split 100% gross equally among the rest.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dec-jan-commodity-seasonality-li-2011 --match yes` (or `--match no --note "..."`)
