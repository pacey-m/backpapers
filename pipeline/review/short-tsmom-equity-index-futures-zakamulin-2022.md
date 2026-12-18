# Short-Term 3-Month Time-Series Momentum on Equity Index Futures (`short-tsmom-equity-index-futures-zakamulin-2022`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Time series momentum in the US stock market: Empirical evidence and theoretical analysis (Valeriy Zakamulin, Javier Giner, 2022). https://doi.org/10.1016/j.irfa.2022.102173
- Found by: openalex (`doi:10.1016/j.irfa.2022.102173#short-term-tsmom-on-equity-index-futures`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1057521922001363/pdf)
- One of several strategies in this paper: Short-term TSMOM on equity index futures: Go long or short ES=F, NQ=F, RTY=F and YM=F (equal weight, 1/4 of NAV each) according to the sign of the trailing 3-month return, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes short-term time-series momentum on the US stock index; the assigned variant applies a 3-month sign rule to the four CME equity index futures, which is implementable and uses different instruments (futures, long and short) than the main S&P 500 entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes: return = close[t]/close[t-3 month-ends]-1. Zero return maps to short. RTY/NQ may have shorter history only if data missing; all start 2012.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review short-tsmom-equity-index-futures-zakamulin-2022 --match yes` (or `--match no --note "..."`)
