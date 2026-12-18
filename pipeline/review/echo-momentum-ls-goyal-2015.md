# Echo Momentum: Long-Short on Returns from Months -12 to -7 (`echo-momentum-ls-goyal-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Is Momentum an Echo? (Amit Goyal, Sunil Wahal, 2015). https://doi.org/10.1017/s0022109015000575
- Found by: openalex (`doi:10.1017/s0022109015000575`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract defines the 'echo' signal: the return over months -12 to -7, skipping the most recent six months. It can be computed from daily closes of S&P 500 members and traded long-short at month-end. Implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On each month-end call, use the columns that have prices at both 126 and 252 sessions back. Decile size is floor(n/10), at least 1. Return an empty or zero-weight portfolio if there are too few valid stocks.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review echo-momentum-ls-goyal-2015 --match yes` (or `--match no --note "..."`)
