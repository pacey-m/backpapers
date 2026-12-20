# Short-Term Outperformance Persistence in iShares Country ETFs (Long-Short) (`etf-short-persistence-ls-rompotis-2011`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Predictable patterns in ETFs' return and tracking error (Gerasimos Georgiou Rompotis, 2011). https://doi.org/10.1108/10867371111110534
- Found by: openalex (`doi:10.1108/10867371111110534`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It reports short-term persistence of iShares ETF outperformance versus the S&P 500, which can be tested as a cross-sectional ETF persistence (momentum) rule on daily prices. Details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 22 closes to get the 21-session return. If an ETF lacks data, drop it for that date. Weights sum to zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review etf-short-persistence-ls-rompotis-2011 --match yes` (or `--match no --note "..."`)
