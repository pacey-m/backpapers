# December Penalty on Year-to-Date Winners (Long-Short) (`december-winner-penalty-ls-andreu-2013`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Seasonal Anomalies in Pension Plans (Laura Andreu, Cristina Ortiz, José Luis Sarto, 2013). https://doi.org/10.1080/15427560.2013.849705
- Found by: openalex (`doi:10.1080/15427560.2013.849705`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract, a tradable idea can be derived: in December, last-year's top performers underperform, so a December-only long-short on S&P 500 stocks sorted by year-to-date return can be tested with free prices. Pension fund returns are not available, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decide only on the last session of November (go on) and the last session of December (flat). Return zero weights in all other months. Fills happen at the next session's close, so the position covers roughly December. If the previous year's last close is not in the window, use 230 sessions back.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review december-winner-penalty-ls-andreu-2013 --match yes` (or `--match no --note "..."`)
