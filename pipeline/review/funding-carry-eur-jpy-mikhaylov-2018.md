# Carry Trade Funded in EUR and JPY, Invested in High-Yield G10 Currencies (`funding-carry-eur-jpy-mikhaylov-2018`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Optimal Carry Trade Strategy Based on Currencies of Energy and Developed Economies (Alexey Yurievich Mikhaylov, Natalia Ewaldovna Sokolinskaya, Anthony Msafiri Nyangarika, 2018). https://doi.org/10.6000/1929-7092.2018.07.54
- Found by: openalex (`doi:10.6000/1929-7092.2018.07.54`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a carry trade that borrows low-rate developed currencies (EUR, JPY) and lends high-rate ones. This can be tested with G10 pairs and their interest-rate differences. RUB and BRL are not available, so the high-yield leg uses G10 currencies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rank the lending currencies by their own rate, derived from each pair's rate difference. Short EUR_USD means short euro, and long USD_JPY means short yen. A long AUD leg is long AUD_USD, and a long CAD leg is short USD_CAD. Weights apply per pair as stated; rank by the rate differential of the currency itself.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review funding-carry-eur-jpy-mikhaylov-2018 --match yes` (or `--match no --note "..."`)
