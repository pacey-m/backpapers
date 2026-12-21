# Frog-in-the-Pan Continuous-Information Momentum (Long-Short) (`frog-in-pan-momentum-ls-da-2014`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Frog in the Pan: Continuous Information and Momentum (Zhi Da, Umit G. Gurun, Mitch Warachka, 2014). https://doi.org/10.1093/rfs/hhu003
- Found by: openalex (`doi:10.1093/rfs/hhu003`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The frog-in-the-pan idea (momentum is stronger when the formation-period return came from many small daily moves) can be computed from daily closes of S&P 500 members, using the information-discreteness measure to sort winners and losers.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily simple returns within the window ending 21 sessions before the decision date (231 returns). Fractions are over the number of daily returns in the window. If fewer than about 50 stocks qualify in a bucket, hold fewer names but still scale each leg to 1.0 (long) and -1.0 (short). Quintile sizes are computed on stocks with valid data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review frog-in-pan-momentum-ls-da-2014 --match yes` (or `--match no --note "..."`)
