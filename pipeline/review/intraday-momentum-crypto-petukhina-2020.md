# Intraday Momentum in Major Cryptocurrencies (12h Signal) (`intraday-momentum-crypto-petukhina-2020`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Rise of the machines? Intraday high-frequency trading patterns of cryptocurrencies (Alla Petukhina, Raphael Constantin Georg Reule, Wolfgang Karl Härdle, 2020). https://doi.org/10.1080/1351847x.2020.1789684
- Found by: openalex (`doi:10.1080/1351847x.2020.1789684`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/1351847X.2020.1789684?needAccess=true)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It points to intraday momentum in crypto, which can be tested with 1-minute Coinbase bars for BTC, ETH and LTC. The exact rule is not given, so I used the standard first-half-of-day predicts second-half formulation.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use bar closes. The 00:01 reference price is the close of the first available bar of the UTC day. If data is missing for a coin on a day, skip that coin that day. Flat weights at close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intraday-momentum-crypto-petukhina-2020 --match yes` (or `--match no --note "..."`)
