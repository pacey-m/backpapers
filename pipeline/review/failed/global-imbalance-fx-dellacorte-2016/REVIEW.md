# Global Imbalance Currency Strategy (Debtor minus Creditor G10 Currencies) (`global-imbalance-fx-dellacorte-2016`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Currency Premia and Global Imbalances (Pasquale Della Corte, Steven Riddiough, Lucio Sarno, 2016). https://doi.org/10.1093/rfs/hhw038
- Found by: openalex (`doi:10.1093/rfs/hhw038`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/13287/1/FX_NFA_full.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's long-short global imbalance (IMB) strategy needs net foreign asset and foreign-currency-liability data that the engine does not have. Because those rankings are very persistent, a fixed G10 creditor/debtor split can approximate them, so we test that with low confidence. The engine's interest-rate data and the free FX prices cover the rest.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.59, annual return: 0.0398, annual vol: 0.0676
- Where: Table 1, IMB column, Developed Countries panel, Oct 1983-Jun 2014, net of bid-ask costs. This is the paper's dynamic nfa/ldc sort, not our fixed approximation.

## Notes from extraction to coding
Weights are constant: AUD_USD +1/6, NZD_USD +1/6, GBP_USD +1/6, USD_CHF +1/6, USD_JPY +1/6, EUR_USD -1/6. Return these on every monthly decision date, including the first one.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review global-imbalance-fx-dellacorte-2016 --match yes` (or `--match no --note "..."`)
