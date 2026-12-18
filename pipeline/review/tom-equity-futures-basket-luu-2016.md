# Turn-of-Month Equity Index Futures Basket (`tom-equity-futures-basket-luu-2016`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Seasonality Effect on the Vietnamese Stock Exchange (Chung Tien Luu, Cuong Hung Pham, Long Pham, 2016). https://doi.org/10.5430/ijfr.v7n3p28
- Found by: openalex (`doi:10.5430/ijfr.v7n3p28#turn-of-month-equity-index-futures`); text used: open-access PDF (https://www.sciedupress.com/journal/index.php/ijfr/article/download/9547/5785), read in memory
- One of several strategies in this paper: Turn-of-month equity index futures: Long ES=F, NQ=F and YM=F equally weighted from the close before the last session of each month through the 4th session of the next month, otherwise flat; daily rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper tests a turn-of-the-month effect on the VN-Index. The rule can be tested as a calendar rule on US equity index futures, and it uses a different signal and instruments from the paper's day-of-week main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute day indices from the session calendar. Decision date d is a session; the target weight applies to the fill at the next session's close. Target = long if next session s satisfies: s is the session immediately before the last session of its month (day -2) up to the 4th session of the next month (day +4) inclusive, which means the position is held across returns of day -1 through day +4. Equivalently, the target is long on decision dates day -3 through day +3 and flat on day +4 and later, until day -3 of the next month. Month-end sessions are inferred from the weekday calendar minus NYSE holidays. Weights are 1/3 each.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-equity-futures-basket-luu-2016 --match yes` (or `--match no --note "..."`)
