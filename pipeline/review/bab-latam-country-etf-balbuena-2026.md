# Betting Against Beta on Latin American Country ETFs (`bab-latam-country-etf-balbuena-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Does the betting against beta strategy work in Latin American equity markets? Evidence from Brazil, Chile, Mexico, and Peru (Paula Ferreira Balbuena, Raphael Moses Roquete, 2026). https://doi.org/10.1590/1808-057x20262676
- Found by: openalex (`doi:10.1590/1808-057x20262676`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's stock-level data is not available, but its core idea, a long-short sort on rolling beta, can be tested on Latin American country ETFs with free daily prices. This is a thin, low-confidence proxy, built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes with 252-session daily returns, aligned on common dates (drop NaNs). ILF has weight 0 at all times. Return an empty (cash) portfolio if ILF variance is zero or fewer than 4 ETFs have complete data. Clip shrunk betas to a minimum of 0.1 before dividing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bab-latam-country-etf-balbuena-2026 --match yes` (or `--match no --note "..."`)
