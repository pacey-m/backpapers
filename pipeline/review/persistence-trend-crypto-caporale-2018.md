# Trend Following on Persistent Cryptocurrencies (BTC, LTC, XRP, DASH) (`persistence-trend-crypto-caporale-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Persistence in the cryptocurrency market (Guglielmo Maria Caporale, Luis A. Gil‐Alana, Alex Plastun, 2018). https://doi.org/10.1016/j.ribaf.2018.01.002
- Found by: openalex (`doi:10.1016/j.ribaf.2018.01.002`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0275531917309200/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says crypto prices show persistence and that trend trading can profit; a simple trend-following rule on the four named coins can be tested with daily Yahoo crypto prices. Details are filled in with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are sign(30-day return)*0.25 per coin, recomputed daily. Zero weight when fewer than 31 closes are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review persistence-trend-crypto-caporale-2018 --match yes` (or `--match no --note "..."`)
