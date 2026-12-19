# Turkey Weekend Hold (Friday Close to Monday Close) on TUR (`weekend-hold-tur-ozturk-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: THE IMPACT OF CALENDAR ANOMALIES ON STOCK RETURN AND VOLATILITY: EVIDENCE FROM TURKISH STOCK MARKET (Mutlu Başaran Öztürk, Mustafa Uysal, Halil ARSLAN, Temur Kayhan, 2018). https://doi.org/10.25287/ohuiibf.381031
- Found by: openalex (`doi:10.25287/ohuiibf.381031#turkey-weekday-effect`); text used: open-access PDF (https://dergipark.org.tr/en/download/article-file/423335), read in memory
- One of several strategies in this paper: Turkey weekday effect: Long TUR from the Friday close to the Monday close (weekend hold) and in cash otherwise, or long-only on the weekday with the highest mean return, testing the day-of-week dummies of the paper. Daily rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's day-of-week dummies on BIST100 show no weekday effect, but the classic Friday-to-Monday weekend hold can still be traded on the TUR ETF with daily closes. Derived from the paper's weekday test, it is distinct from the main entry because it is a weekly calendar rule rather than a monthly or religious one.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision on the second-to-last session of a week gives weight 1; every other decision date gives weight 0. This produces a position held from the last session's close to the next week's first session's close. Determine week membership with ISO calendar week of session dates and handle weeks with a single session by never entering.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekend-hold-tur-ozturk-2018 --match yes` (or `--match no --note "..."`)
