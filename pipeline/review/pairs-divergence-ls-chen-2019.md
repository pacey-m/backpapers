# Equity Pairs Trading: Divergence from Correlated Peers (Long-Short) (`pairs-divergence-ls-chen-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Empirical Investigation of an Equity Pairs Trading Strategy (Huafeng Chen, Shaojun Chen, Zhuo Chen, Feng Li, 2019). https://doi.org/10.1287/mnsc.2017.2825
- Found by: openalex (`doi:10.1287/mnsc.2017.2825`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The pairs-trading signal (a stock's return versus the return of its 50 most correlated peers) uses only prices and can be run on point-in-time S&P 500 members as a long-short monthly strategy, written from the abstract and standard assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with any NaN in the 480-session window. Use a correlation matrix of daily returns (numpy corrcoef) and exclude self-correlation when picking the 50 peers. Month return uses close at the decision date versus the close 21 sessions earlier (or the previous month-end close if available). Decile size = max(1, n//10). If fewer than 100 eligible stocks, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pairs-divergence-ls-chen-2019 --match yes` (or `--match no --note "..."`)
