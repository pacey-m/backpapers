# Global Imbalance Currency Spread (Debtor minus Creditor G10) (`global-imbalance-fx-dellacorte-2016`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Currency Premia and Global Imbalances (Pasquale Della Corte, Steven Riddiough, Lucio Sarno, 2016). https://doi.org/10.1093/rfs/hhw038
- Found by: openalex (`doi:10.1093/rfs/hhw038`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/13287/1/FX_NFA_full.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's signal (net foreign assets and the share of external liabilities in domestic currency) cannot be computed from prices, but it is very persistent across G10 countries. A fixed creditor-versus-debtor currency spread approximates it using the engine's G10 forex data, so I implement it as a low-confidence proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.59, annual return: 0.0398, annual vol: 0.0676
- Where: Table 1, IMB factor (P5 minus P1), developed countries, Oct 1983 to Jun 2014, net of transaction costs. The sort uses actual nfa and ldc data, not our fixed proxy.

## Notes from extraction to coding
Weights are fixed at every month-end decision. Rebalance monthly to the same targets; the main turnover comes from drift. Check that the signs of the USD_xxx pairs are as specified in the rules: long USD_CHF, USD_JPY and USD_NOK, short USD_SEK, short EUR_USD.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review global-imbalance-fx-dellacorte-2016 --match yes` (or `--match no --note "..."`)
