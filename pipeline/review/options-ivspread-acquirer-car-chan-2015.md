# Option Implied Volatility Spread Before Acquirer Announcements (`options-ivspread-acquirer-car-chan-2015`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Informational Content of Options Trading on Acquirer Announcement Return (Konan Chan, Li Ge, Tse‐Chun Lin, 2015). https://doi.org/10.1017/s0022109015000484
- Found by: openalex (`doi:10.1017/s0022109015000484`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signals are option-implied volatility spread and skew, measured on the acquirer's options before M&A announcements. The strategy also needs M&A announcement dates. Neither can be obtained from free daily closing prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review options-ivspread-acquirer-car-chan-2015 --match yes` (or `--match no --note "..."`)
