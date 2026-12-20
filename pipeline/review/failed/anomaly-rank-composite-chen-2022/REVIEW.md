# Price-Based Anomaly Rank Composite, Long-Short Deciles (`anomaly-rank-composite-chen-2022`)

- Outcome: **failed** on 2026-12-20 (AI-generated, unverified)
- Paper: Zeroing In on the Expected Returns of Anomalies (Andrew Y. Chen, Mihail Velikov, 2022). https://doi.org/10.1017/s0022109022000874
- Found by: openalex (`doi:10.1017/s0022109022000874`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/945133D5A3ECEEAF466AEE91551FD225/S0022109022000874a.pdf/div-class-title-zeroing-in-on-the-expected-returns-of-anomalies-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mostly a measurement study, but its combination strategy (long-short deciles on a rank-averaged composite of many anomalies) can be approximated with a price-only subset of the anomalies on point-in-time S&P 500 members. This is a loose proxy, since the accounting-based anomalies and the 120-month fitting window cannot be used.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only members present on the decision date. Require at least 252 sessions plus 1 of history per stock, otherwise skip that stock. Decile size = floor(n/10), minimum 1. Weights sum to +1 on the long side and -1 on the short side. A rebalance only changes the target weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review anomaly-rank-composite-chen-2022 --match yes` (or `--match no --note "..."`)
