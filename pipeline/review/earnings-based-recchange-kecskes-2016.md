# Earnings-Based Analyst Recommendation Change Drift (`earnings-based-recchange-kecskes-2016`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Do Earnings Estimates Add Value to Sell-Side Analysts’ Investment Recommendations? (Ambrus Kecskés, Roni Michaely, Kent L. Womack, 2016). https://doi.org/10.1287/mnsc.2015.2385
- Found by: openalex (`doi:10.1287/mnsc.2015.2385`); text used: open-access PDF (https://utoronto.scholaris.ca/bitstreams/5fd12aaa-5e8f-4424-a156-f4254b3e5768/download), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the combination of analyst recommendation changes and concurrent analyst earnings-estimate revisions from I/B/E/S. No free daily price series can supply or approximate this data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.095, annual return: None, annual vol: None
- Where: Table 5 Panel B, conditional strategy, 21-day holding period, long-short, Sharpe ratio 1.095 (four-factor alpha 3.114% per holding period, 1994-2010).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review earnings-based-recchange-kecskes-2016 --match yes` (or `--match no --note "..."`)
