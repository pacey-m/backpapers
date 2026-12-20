# Weekly Overreaction Fade on Commodity, Bond and Equity Futures (`weekly-overreaction-fade-futures-caporale-2018`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Long-term price overreactions: are markets inefficient? (Guglielmo Maria Caporale, Luis A. Gil‐Alana, Alex Plastun, 2018). https://doi.org/10.1007/s12197-018-9464-8
- Found by: openalex (`doi:10.1007/s12197-018-9464-8#weekly-overreaction-fade-on-futures`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s12197-018-9464-8.pdf), read in memory
- One of several strategies in this paper: Weekly overreaction fade on futures: The same rule applied to weekly closes of gold (GC=F), WTI crude (CL=F), the E-mini S&P 500 (ES=F), 10-year T-notes (ZN=F) and copper (HG=F). When the weekly close-based range exceeds the 30-week mean plus one standard deviation, take the opposite position for one week. Weekly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The weekly overreaction-fade rule (range above the 30-week mean plus one standard deviation, then take the opposite position for one week) can be computed from daily closes, so it can be tested on CME futures. Only the price range needs approximating, because high and low prices are not available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only returns/ratios of the back-adjusted closes. Build weeks from the date index (group by ISO week); drop an incomplete current week only if the decision date is not the week's last session. Require at least 31 completed weeks before trading; otherwise weight 0. Weights are non-persistent: recompute each week, no carry-over of positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekly-overreaction-fade-futures-caporale-2018 --match yes` (or `--match no --note "..."`)
