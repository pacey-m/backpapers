# Beta-Hedged Factor ETF Portfolio (`beta-hedged-factor-etfs-blitz-2023`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: The Cross-Section of Factor Returns (David C. Blitz, 2023). https://doi.org/10.3905/jpm.2023.1.556
- Found by: openalex (`doi:10.3905/jpm.2023.1.556`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its core finding is that factor premia are much more stable once beta-adjusted, so I implemented beta-hedged long positions in equity factor ETFs against SPY, which uses only free daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use simple daily returns for the beta regression: beta = cov(r_etf, r_spy) / var(r_spy) over the last 252 sessions. If an ETF has fewer than 252 sessions of history, set its weight to 0. The SPY weight is never positive.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review beta-hedged-factor-etfs-blitz-2023 --match yes` (or `--match no --note "..."`)
