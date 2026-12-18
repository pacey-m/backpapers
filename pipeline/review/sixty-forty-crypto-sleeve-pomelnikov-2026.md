# 60/40 Portfolio with a 2% Bitcoin Sleeve (`sixty-forty-crypto-sleeve-pomelnikov-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Cryptocurrency as a New Instrument of Investment Assets in the U.S. Market (Alex Pomelnikov, Gilbert Werema, 2026). https://doi.org/10.33423/c2amr465
- Found by: openalex (`doi:10.33423/c2amr465`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a classical 60/40 portfolio with a small (1-3%) crypto allocation. That can be implemented as a monthly-rebalanced static mix, using GBTC as the Bitcoin proxy because the engine does not allow crypto pairs mixed with stocks or ETFs. This is a pure allocation scheme, so it is low priority.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Fixed weights SPY 0.588, AGG 0.392, GBTC 0.02 at each month-end. If GBTC has no price, hold zero in it and keep the other weights unchanged.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sixty-forty-crypto-sleeve-pomelnikov-2026 --match yes` (or `--match no --note "..."`)
