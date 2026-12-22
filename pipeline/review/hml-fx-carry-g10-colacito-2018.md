# G10 HML-FX Carry Portfolio (High-minus-Low Interest Rate Currencies) (`hml-fx-carry-g10-colacito-2018`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Currency Risk Factors in a Recursive Multicountry Economy (Riccardo Colacito, Mariano Massimiliano Croce, Federico Gavazzoni, Robert Ready, 2018). https://doi.org/10.1111/jofi.12720
- Found by: openalex (`doi:10.1111/jofi.12720`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says the model replicates the HML-FX carry-trade strategy (long high-rate currencies, short low-rate currencies, G10), which the engine can test directly with G10 pairs and their interest rates. The HML-NFA strategy needs net foreign asset data and is left out.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's interest-rate-difference accessor per pair. If USD falls in the top or bottom 3, only the other legs are traded. Keep weights at 1/3 and don't renormalize. Rebalance at month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hml-fx-carry-g10-colacito-2018 --match yes` (or `--match no --note "..."`)
