# Short Thai Equities on Mondays (THD) (`monday-short-thailand-etf-wuthisatian-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: An examination of calendar anomalies: evidence from the Thai stock market (Rattaphon Wuthisatian, 2021). https://doi.org/10.1108/jes-06-2020-0298
- Found by: openalex (`doi:10.1108/jes-06-2020-0298`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a Monday-negative day-of-week effect and a positive January effect in Thai stocks. Both can be tested with daily closes of the US-listed iShares MSCI Thailand ETF (THD), so I implement the Monday short as the main rule and list the January long separately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are set so the held position spans only the Fri close to Mon close interval: -1 on Thursday decision dates, 0 on all others including Friday. Use the weekday of each session date. THD has thin liquidity but a long history since 2008.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-short-thailand-etf-wuthisatian-2021 --match yes` (or `--match no --note "..."`)
