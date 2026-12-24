# Santa Claus Rally on QQQ (Year-End Window) (`santa-claus-qqq-agrrawal-2015`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Seasonality in Stock and Bond ETFs (2001—2014): The Months Are Getting Mixed Up but Santa Delivers on Time (Pankaj Agrrawal, Matthew Skaves, 2015). https://doi.org/10.3905/joi.2015.24.3.129
- Found by: openalex (`doi:10.3905/joi.2015.24.3.129#santa-claus-rally-on-qqq`); text used: abstract only (no open full text)
- One of several strategies in this paper: Santa Claus rally on QQQ: Long QQQ from the last five sessions of December through the first two sessions of January, in cash otherwise; daily rebalancing with a calendar trigger.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Santa Claus rally is a pure calendar rule that daily QQQ closes can test directly. It is a different instrument and signal from the paper's other effects, and the library entry santa-claus-rally-es-rossi-2015 is another paper's version on ES futures.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify the last five NYSE sessions of each December and the first two sessions of each January using the available QQQ session dates. Take the first two January sessions of the year after the December in question. On dates inside the window return weight 1 for QQQ, otherwise 0. The first decision date is in 2018; there is no warm-up requirement.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review santa-claus-qqq-agrrawal-2015 --match yes` (or `--match no --note "..."`)
