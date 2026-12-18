# Carry Trade Funded in EUR and JPY (`euro-yen-funded-carry-mikhaylov-2018`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Optimal Carry Trade Strategy Based on Currencies of Energy and Developed Economies (Alexey Yurievich Mikhaylov, Natalia Ewaldovna Sokolinskaya, Anthony Msafiri Nyangarika, 2018). https://doi.org/10.6000/1929-7092.2018.07.54
- Found by: openalex (`doi:10.6000/1929-7092.2018.07.54`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a carry trade that borrows in low-rate developed currencies (EUR, JPY) and lends in high-rate currencies. This can be tested with G10 currency pairs and their interest-rate differentials, with RUB and BRL replaced by G10 currencies.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Pairs must be traded in the quoting convention given by the engine. Use only the listed pairs: for JPY funding use AUD_JPY, NZD_JPY, GBP_JPY, CAD_JPY, NOK_JPY (long). For EUR funding use EUR_AUD, EUR_NZD, EUR_GBP, EUR_CAD, EUR_NOK (short, weight negative) . Replace pairs not in the instruments list as needed; AUD_USD, NZD_USD, GBP_USD, EUR_USD, USD_JPY, USD_CAD, USD_NOK are included only as optional helpers and may be left at weight 0. If the engine lacks a pair, drop it (do not substitute). Use the interest-rate difference supplied by the engine to determine signs and sort order.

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
      `python -m pipeline review euro-yen-funded-carry-mikhaylov-2018 --match yes` (or `--match no --note "..."`)
