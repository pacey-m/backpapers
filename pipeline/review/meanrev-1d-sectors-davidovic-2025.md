# One-Day Mean Reversion on US Indices and Sector ETFs (`meanrev-1d-sectors-davidovic-2025`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: News Sentiment and Stock Market Dynamics: A Machine Learning Investigation (Milivoje Davidović, Jacqueline McCleary, 2025). https://doi.org/10.3390/jrfm18080412
- Found by: openalex (`doi:10.3390/jrfm18080412`); text used: open-access PDF (https://www.mdpi.com/1911-8074/18/8/412/pdf?version=1753499557), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's headline sentiment strategy needs news-headline scores (not replicable), but it also tests a price-only 1-day mean-reversion rule on equity indices and S&P sectors, which daily ETF closes can test directly. That rule is implemented here; the paper itself finds it unprofitable after costs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are recomputed every day from the last 1-day close-to-close return. A return of exactly 0 gives weight 0. Require at least 2 closes. Turnover is high, and that is expected.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review meanrev-1d-sectors-davidovic-2025 --match yes` (or `--match no --note "..."`)
