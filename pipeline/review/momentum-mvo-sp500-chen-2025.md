# Weekly Momentum Screen with Mean-Variance Weights on S&P 500 Stocks (`momentum-mvo-sp500-chen-2025`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Momentum-Driven Mean-Variance Optimization Strategy for Large-Cap U.S. Stocks (Siyan Chen, 2025). https://doi.org/10.54254/2754-1169/2025.lh25530
- Found by: openalex (`doi:10.54254/2754-1169/2025.lh25530`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a weekly momentum screen on large-cap US stocks followed by mean-variance weighting. This can be built from daily prices of S&P 500 members (point-in-time) with standard choices for the unstated details.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only members present with full data over the 252-session window. Use numpy only. Weekly decisions: the last session of each week. Cap-and-redistribute loop: cap at 0.2, redistribute the excess proportionally among uncapped weights, repeat until none exceed the cap. With 15 names and a 20% cap the cap is always feasible.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-mvo-sp500-chen-2025 --match yes` (or `--match no --note "..."`)
