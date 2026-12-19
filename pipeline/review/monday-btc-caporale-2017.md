# Bitcoin Monday Effect (`monday-btc-caporale-2017`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The Day of the Week Effect in the Crypto Currency Market (Guglielmo Maria Caporale, Alex Plastun, 2018). https://doi.org/10.1016/j.frl.2018.11.012
- Found by: openalex (`doi:10.1016/j.frl.2018.11.012`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1544612318304240/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a Monday effect in Bitcoin, which can be traded directly with BTC-USD daily closes. Details are filled in with the most standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Intended behaviour: hold BTC-USD from Sunday's close to Monday's close, which is the Monday return. Because trades fill at the next session's close, set target weight +1.0 on the decision made on Saturday (UTC) so it fills at Sunday's close, and set weight 0 on the decision made on Sunday so it exits at Monday's close. All other days weight 0. Ignore the contradictory wording in the rules about a Sunday decision: use the Saturday-in, Sunday-out implementation. Crypto costs are 25 bps per trade, so expect heavy cost drag: about 104 round trips a year.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-btc-caporale-2017 --match yes` (or `--match no --note "..."`)
