# Retail-Style Crypto Momentum (Time-Series, Large Coins) (`retail-crypto-momentum-basket-kogan-2024`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Are cryptos different? Evidence from retail trading (Shimon Kogan, Igor Makarov, Marina Niessner, Antoinette Schoar, 2024). https://doi.org/10.1016/j.jfineco.2024.103897
- Found by: openalex (`doi:10.1016/j.jfineco.2024.103897`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says retail traders follow momentum in crypto, so a crypto momentum rule (past return sign over a short window) can be tested with daily crypto prices. Details are assumed, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are signal/5 per coin; a zero return gives weight 0. Crypto calendar is 365 days. Daily turnover can be high, and costs are 25 bps per unit traded, so expect a cost drag.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review retail-crypto-momentum-basket-kogan-2024 --match yes` (or `--match no --note "..."`)
