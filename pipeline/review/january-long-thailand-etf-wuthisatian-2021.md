# January-Only Long Thailand ETF (`january-long-thailand-etf-wuthisatian-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: An examination of calendar anomalies: evidence from the Thai stock market (Rattaphon Wuthisatian, 2021). https://doi.org/10.1108/jes-06-2020-0298
- Found by: openalex (`doi:10.1108/jes-06-2020-0298#january-long-thai-etf`); text used: abstract only (no open full text)
- One of several strategies in this paper: January long Thai ETF: Hold THD long only during January (decision on the last session of December, exit on the last session of January) and stay in cash otherwise, monthly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's January-effect finding for Thai stocks can be tested with the Thailand ETF (THD) using a simple monthly calendar rule. It is a different signal from the weekday entry, which already covers the main strategy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decisions: weight 1.0 if the decision date is in December, else 0.0. This holds THD through January and trades about twice a year. No warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-long-thailand-etf-wuthisatian-2021 --match yes` (or `--match no --note "..."`)
