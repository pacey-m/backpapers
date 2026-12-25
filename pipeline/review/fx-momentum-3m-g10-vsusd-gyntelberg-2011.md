# G10 FX 3-Month Cross-Sectional Momentum vs USD (`fx-momentum-3m-g10-vsusd-gyntelberg-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: FX strategies in periods of distress (Jacob Gyntelberg, Andreas Schrimpf, 2011). https://econpapers.repec.org/article/bisbisqtr/1112e.htm
- Found by: openalex (`title:fx strategies in periods of distress#g10-fx-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: G10 FX momentum: Each month, rank the nine G10 currencies against USD by their past 3-month return, go long the top 3 and short the bottom 3 with equal weights, using G10 currency pairs.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes FX momentum among widely practised short-term multicurrency strategies. A 3-month cross-sectional G10 momentum rule can be built directly from daily G10 pair prices. It is a different signal family from the paper's carry strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log price changes over 63 weekday sessions. Flip the sign for USD_XXX pairs to get the currency's strength against USD. Break ties by pair order. Weights are set only on rebalance dates; the engine charges rollover and costs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-momentum-3m-g10-vsusd-gyntelberg-2011 --match yes` (or `--match no --note "..."`)
