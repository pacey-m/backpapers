# Foreign Industry Returns Predict US Sector Returns (`foreign-industry-leadlag-huang-2015`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Thinking Outside the Borders: Investors' Underreaction to Foreign Operations Information (Xing Huang, 2015). https://doi.org/10.1093/rfs/hhv039
- Found by: openalex (`doi:10.1093/rfs/hhv039`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a long-short strategy that trades US multinationals on lagged foreign industry returns. I tested it with a loose sector-ETF proxy built from daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 21-session returns computed on the decision date. Global ETFs get weight 0 at all times. If any ETF has missing data on the decision date, hold the previous weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review foreign-industry-leadlag-huang-2015 --match yes` (or `--match no --note "..."`)
