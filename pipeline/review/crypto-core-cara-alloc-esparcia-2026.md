# Risk-Averse Allocation over a Traditional Crypto Core (PolitiFi proxy) (`crypto-core-cara-alloc-esparcia-2026`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: PolitiFi in the 2024 U.S. election cycle: Technical analysis of its role in crypto portfolio diversification and efficiency (Carlos Esparcia, Antonio Díaz, Razvan Sabin, Enrique Jiménez-Rodríguez, 2026). https://doi.org/10.1016/j.ribaf.2026.103698
- Found by: openalex (`doi:10.1016/j.ribaf.2026.103698`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0275531926004289/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. The PolitiFi tokens have no usable Yahoo history, so I implemented a loose proxy: a rolling risk-averse mean-variance allocation over the traditional crypto base the abstract calls the most reliable core. Confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use calendar-day closes on the 24/7 crypto calendar. 'W' means the last session of each week. Skip a coin with fewer than 45 observations (weight 0). If var_i is 0, set w_i = 0. The first decision is whenever 45 days of history exist.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-core-cara-alloc-esparcia-2026 --match yes` (or `--match no --note "..."`)
