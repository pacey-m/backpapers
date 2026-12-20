# Hold Wednesday-to-Friday, Skip Monday-Tuesday (Day-of-Week Effect) (`wed-fri-weekday-long-thushara-2014`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Day of the Week Effect of Stock Returns: Empirical Evidence from Colombo Stock Exchange (S.C. Thushara, Prabath Perera, 2014). https://doi.org/10.4038/kjm.v1i2.6451
- Found by: openalex (`doi:10.4038/kjm.v1i2.6451`); text used: open-access PDF (https://storage.googleapis.com/jnl-sljo-j-kjm-files/journals/1/articles/6451/submission/proof/6451-1-22901-2-10-20140204.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's recommended rule (hold the index on Wednesday, Thursday and Friday, stay out on Monday and Tuesday) can be tested with daily closes on a liquid US equity ETF, though not on the Colombo ASPI itself.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight depends only on the decision date's weekday (Mon=0..Sun=6): 1.0 if weekday in {0,1,2}, else 0. Return the full target each day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review wed-fri-weekday-long-thushara-2014 --match yes` (or `--match no --note "..."`)
