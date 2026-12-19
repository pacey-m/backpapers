# January Effect in Euro Country ETFs (France, Germany, Italy, Spain) (`january-effect-euro-country-etfs-rossi-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Efficient Market Hypothesis And Stock Market Anomalies: Empirical Evidence In Four European Countries (Matteo Rossi, Ardi Gunardi, 2018). https://doi.org/10.19030/jabr.v34i1.10111
- Found by: openalex (`doi:10.19030/jabr.v34i1.10111#january-effect-in-euro-country-etfs`); text used: abstract only (open-access PDF unreadable or too short)
- One of several strategies in this paper: January effect in euro country ETFs: Hold an equal-weight basket of EWQ, EWG, EWI and EWP from the last session of December to the last session of January. Stay in cash for the rest of the year. Rebalance monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The January effect in euro-area country ETFs can be tested with daily closes of EWQ, EWG, EWI and EWP. It is a calendar rule, so it does not copy the paper's other entries (turn-of-month, weekday).

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decisions. In the decision on the last session of December, go long 25% each. In the decision on the last session of January, go to all zeros. At all other month-ends hold zero. The first decision date is December 2017, so January 2018 is covered if there is warm-up data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-euro-country-etfs-rossi-2018 --match yes` (or `--match no --note "..."`)
