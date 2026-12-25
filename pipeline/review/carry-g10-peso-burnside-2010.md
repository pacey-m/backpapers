# G10 Currency Carry Trade (Peso Problem Paper) (`carry-g10-peso-burnside-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Do Peso Problems Explain the Returns to the Carry Trade? (Craig Burnside, Martin Eichenbaum, Isaac Kleshchelski Y, Sergio Tavares Rebelo, 2011). https://doi.org/10.1093/rfs/hhq138
- Found by: openalex (`doi:10.1093/rfs/hhq138`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes the classic currency carry trade (borrow low-rate, lend high-rate currencies), which the engine supports directly with G10 pairs and their interest-rate differences. Details are filled with standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute each currency's relative rate to USD from the pair's annual interest-rate difference (base minus quote). For USD_xxx pairs, the currency xxx is the quote, so its rate vs USD is minus the difference; for xxx_USD it is plus the difference. Include USD with 0 in the ranking. Long group weight total +1, short group total -1 (each member 1/3). A long currency position = long xxx_USD or short USD_xxx. If USD is a member of a group, skip its leg (no position), so exposure is lower. Stay at gross <= 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-g10-peso-burnside-2010 --match yes` (or `--match no --note "..."`)
