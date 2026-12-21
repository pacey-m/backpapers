# Quintile Winner-Minus-Loser Momentum on S&P 500 Stocks (`momentum-quintile-ls-sp500-aslan-2026`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Borsa İstanbul Hisse Senedi Piyasasında Momentum ve Zıtlık Stratejilerinin Kriz Dönemlerinde İncelenmesi (Sevde ASLAN, Özge Sezgin Alp, 2026). https://doi.org/10.20491/isarder.2026.2331
- Found by: openalex (`doi:10.20491/isarder.2026.2331`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a winner-minus-loser quintile strategy on past returns (momentum versus contrarian), which can be tested long-short on point-in-time S&P 500 stocks using daily closes. Formation and holding periods are not in the abstract, so I fill them with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 126-session return = close_t / close_{t-126} - 1. Quintile sizes: n = floor(0.2 * valid count), at least 1. Rebalance on the last session of each month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-quintile-ls-sp500-aslan-2026 --match yes` (or `--match no --note "..."`)
