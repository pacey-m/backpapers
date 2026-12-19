# US Equity-Index Futures Friday-Long / Weekend-Short (`equity-futures-fri-long-mon-short-kristjanpoller-2012`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: DAY OF THE WEEK EFFECT IN LATIN AMERICAN STOCK MARKETS (Werner Kristjanpoller, 2012). https://doi.org/10.4067/s0718-88702012000100004
- Found by: openalex (`doi:10.4067/s0718-88702012000100004#equity-index-futures-friday-long-monday-short`); text used: open-access PDF (http://www.scielo.cl/pdf/rae/v27n1/art04.pdf), read in memory
- One of several strategies in this paper: Equity-index futures Friday-long/Monday-short: Using ES=F, NQ=F, RTY=F and YM=F, hold equal-weight long from Thursday's close to Friday's close and short from Friday's close to Monday's close, flat otherwise, with daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's Friday-high / Monday-low pattern can be traded as a calendar rule on CME equity-index futures with daily settlement prices. The Latin American indices themselves are not available, so US index futures are used. The long Thursday-to-Friday, short Friday-to-Monday rule is distinct from the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are set the session before the holding window because fills occur at the next session's close. Wed decision: +0.25 each. Thu decision: -0.25 each. Fri, Mon and Tue decisions: 0. Return explicit target weights each day. Ties to the real weekday use the decision date's weekday. If a holiday shifts the sequence, treat the decision as the session preceding the target session: if Thursday is a holiday, the Wednesday decision sets long and the next session (Friday) must fill; keep it simple and use the weekday of the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review equity-futures-fri-long-mon-short-kristjanpoller-2012 --match yes` (or `--match no --note "..."`)
