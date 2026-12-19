# Cross-Sectional Cryptocurrency Momentum (Weekly Winners minus Losers) (`crypto-xs-momentum-grobys-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Cryptocurrencies and momentum (Klaus Grobys, Niranjan Sapkota, 2019). https://doi.org/10.1016/j.econlet.2019.03.028
- Found by: openalex (`doi:10.1016/j.econlet.2019.03.028`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0165176519301077/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a standard cross-sectional momentum strategy on cryptocurrencies, which can be tested with daily Yahoo crypto pairs. Details are filled with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only coins with a valid price today and 28 days earlier. If fewer than 6 coins are eligible, hold no positions. Weights: longs +0.5/n_long each, shorts -0.5/n_short each.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-xs-momentum-grobys-2019 --match yes` (or `--match no --note "..."`)
