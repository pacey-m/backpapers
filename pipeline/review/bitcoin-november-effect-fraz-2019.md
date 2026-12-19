# Bitcoin November Seasonal Long (`bitcoin-november-effect-fraz-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Seasonality in Bitcoin Market (Ahmad Fraz, Arshad Hassan, Sumayya Chughtai, 2019). https://doi.org/10.51239/nrjss.v0i0.78
- Found by: openalex (`doi:10.51239/nrjss.v0i0.78#bitcoin-november-effect`); text used: abstract only (open-access PDF unreadable or too short)
- One of several strategies in this paper: Bitcoin November effect: Hold BTC-USD long throughout November (enter at the October month-end close, exit at the November month-end close) and hold cash in the other eleven months. Daily rebalancing on the 24/7 calendar.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a November calendar effect in Bitcoin that can be traded directly on BTC-USD daily closes. It uses a month-of-year signal, which is distinct from the Monday-effect main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight is 1.0 if the decision date is on or after Oct 31 and before Nov 30 (the date's month is November, or it is Oct 31); on Nov 30 and in other months it is 0. Return the target weight each day, which is equivalent to a no-change rule. The strategy is flat before the first October 31 within the data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bitcoin-november-effect-fraz-2019 --match yes` (or `--match no --note "..."`)
