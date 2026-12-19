# Momentum with a Buy/Hold Spread (Turnover-Reduced Long-Short) (`buyhold-spread-momentum-novymarx-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: A Taxonomy of Anomalies and Their Trading Costs (Robert Novy‐Marx, Mihail Velikov, 2015). https://doi.org/10.1093/rfs/hhv063
- Found by: openalex (`doi:10.1093/rfs/hhv063`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's central idea is a buy/hold spread that cuts turnover for anomaly portfolios. Applied to a price-only anomaly (12-1 momentum) on point-in-time S&P 500 members, it gives a long-short rule the engine can run. Only the abstract was available, so the details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The strategy must keep state between calls: the sets of held longs and shorts, rebuilt from the current positions if the engine provides them. Compute percentiles among eligible stocks only. Skip the month's trades if fewer than 50 stocks are eligible.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review buyhold-spread-momentum-novymarx-2015 --match yes` (or `--match no --note "..."`)
