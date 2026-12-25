# G10 FX Carry Basket (Distress Tail-Risk Study) (`fx-carry-distress-gyntelberg-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: FX strategies in periods of distress (Jacob Gyntelberg, Andreas Schrimpf, 2011). https://econpapers.repec.org/article/bisbisqtr/1112e.htm
- Found by: openalex (`title:fx strategies in periods of distress`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes the classic multicurrency carry trade, which can be tested directly with G10 currency pairs and their interest-rate differences. The details are not given, so I used the standard choices and recorded them as deviations.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's per-pair annual rate difference. Check whether it is base minus quote and flip the sign for USD-base pairs so that the carry is always foreign-currency rate minus USD rate. Skip a rebalance if any rate is missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-distress-gyntelberg-2011 --match yes` (or `--match no --note "..."`)
