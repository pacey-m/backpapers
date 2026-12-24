# Safety in Summer: Intermediate Treasuries from May to August (`safety-in-summer-ief-agrrawal-2015`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Seasonality in Stock and Bond ETFs (2001—2014): The Months Are Getting Mixed Up but Santa Delivers on Time (Pankaj Agrrawal, Matthew Skaves, 2015). https://doi.org/10.3905/joi.2015.24.3.129
- Found by: openalex (`doi:10.3905/joi.2015.24.3.129#safety-in-summer-bonds`); text used: abstract only (no open full text)
- One of several strategies in this paper: Safety in Summer bonds: Long IEF (or TLT) from the end of April to the end of August and in cash otherwise, testing the bond summer-strength effect the paper introduces; monthly rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's bond 'Safety in Summer' effect can be tested as a calendar rule on a liquid Treasury ETF with daily prices. The rule is long IEF over the summer and in cash otherwise, which differs from the stock-based main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight is 1.0 on month-end decisions in April, May, June and July, otherwise 0. IEF has traded since 2002, so history is not an issue.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review safety-in-summer-ief-agrrawal-2015 --match yes` (or `--match no --note "..."`)
