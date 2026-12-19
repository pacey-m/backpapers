# Bitcoin Long-Monday Day-of-Week Effect (`monday-long-btc-hamurcu-2022`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Examining The Existence Of Day-Of-Week And Month-Of-Year Anomalies In Bitcoin (Çağrı Hamurcu, 2022). https://doi.org/10.53306/klujfeas.1062270
- Found by: openalex (`doi:10.53306/klujfeas.1062270`); text used: open-access PDF (https://dergipark.org.tr/en/download/article-file/2209725), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's most consistent return finding is a positive Monday effect in Bitcoin across all three sample periods, which can be traded directly as a long-Monday rule on BTC-USD daily data. The EGARCH volatility findings cannot be traded, so the Monday mean effect is used.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight is 1.0 only on decision dates that are Saturdays (UTC) and 0 on all other days. With next-session-close execution this holds BTC from the Sunday close to the Monday close. Verify the weekday with the pandas index dayofweek (Saturday = 5). Return 0 for the first dates before enough history is available if needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-long-btc-hamurcu-2022 --match yes` (or `--match no --note "..."`)
