# G10 Carry Trade with Exchange-Rate Volatility Filter (`carry-fxvol-filter-g10-kirik-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Determinants of Carry Trade Investments: An ARDL Model Analysis for Türkiye (Sercan KIRIK, Fatih KONAK, 2026). https://doi.org/10.5281/zenodo.25517133
- Found by: openalex (`doi:10.5281/zenodo.25517133`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is an ARDL study of carry-trade flows into Türkiye and gives no trading rule. The carry trade it describes (long high-yield currencies, short low-yield) can be tested on G10 pairs, with an exchange-rate-volatility filter since the paper finds flows react to FX risk. This is a loose proxy built from the abstract.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If fewer than 500 sessions of history are available, use all available history, with a minimum of 120 sessions, for the volatility percentile. Weights are zero before the first month-end where all data exist.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review carry-fxvol-filter-g10-kirik-2026 --match yes` (or `--match no --note "..."`)
