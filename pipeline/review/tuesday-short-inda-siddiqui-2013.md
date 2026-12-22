# Tuesday Short on India ETF (INDA) (`tuesday-short-inda-siddiqui-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Market Efficiency and Anomalies: Evidences from S&P CNX NIFTY (Taufeeque Ahmad Siddiqui, Isha Narula, 2013). https://doi.org/10.1177/0972262913496728
- Found by: openalex (`doi:10.1177/0972262913496728#tuesday-short-on-india-etf`); text used: abstract only (no open full text)
- One of several strategies in this paper: Tuesday short on India ETF: The paper reports negative mean Tuesday returns on the Nifty. Short INDA from Monday's close to Tuesday's close and stay in cash otherwise, with daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports a negative mean Tuesday return on the Nifty, which can be traded as a short in INDA from Monday's close to Tuesday's close. It differs from the main (November effect) entry because it uses a weekday signal and trades short.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekday logic: if the decision date is a Friday, return -1.0 for INDA; otherwise return 0.0. If Friday is a holiday, use the last session of the week as the Friday equivalent. Trading cost is 5 bps per unit traded, about 2 round trips per week. The first decision needs no warm-up.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tuesday-short-inda-siddiqui-2013 --match yes` (or `--match no --note "..."`)
