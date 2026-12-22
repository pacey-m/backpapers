# Low-Volume Currency Reversal (FX Volume) (`lvrcs-fx-volume-reversal-cespa-2022`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Foreign Exchange Volume (Giovanni Cespa, Antonio Gargano, Steven Riddiough, Lucio Sarno, 2022). https://doi.org/10.1093/rfs/hhab095
- Found by: openalex (`doi:10.1093/rfs/hhab095`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/26131/1/DP16128.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy's signal is abnormal FX volume (from CLS settlement data), which no free daily price series provides. A plain daily currency reversal without the volume filter would be a different strategy, since the paper shows the high-volume reversal earns roughly nothing.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.7, annual return: 0.176, annual vol: None
- Where: Table 5 Panel A, LVRCS using total volume, gross of transaction costs. After Olsen bid-ask costs (Panel B) the mean is 10.0% and the Sharpe ratio is 0.91.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lvrcs-fx-volume-reversal-cespa-2022 --match yes` (or `--match no --note "..."`)
