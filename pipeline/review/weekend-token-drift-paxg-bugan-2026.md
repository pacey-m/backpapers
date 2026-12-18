# Weekend Tokenized-Gold Return Drift (PAXG) (`weekend-token-drift-paxg-bugan-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: WEEKEND PRICE DISCOVERY IN TOKENIZED GOLD: INFORMATION, NOISE AND GEOPOLITICAL RISK (Mehmet Fatih Buğan, 2026). https://doi.org/10.62001/gsijses.2067804
- Found by: openalex (`doi:10.62001/gsijses.2067804`); text used: open-access PDF (https://dergipark.org.tr/tr/download/article-file/6581442), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's own test (weekend token return versus the gold reopening) needs spot gold alongside tokens, and the engine cannot mix crypto with other instruments. The nearest tradable idea is a PAXG-only rule: the sign of the weekend token move predicts gold's later drift on Monday and Tuesday. This is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify Sundays by the UTC weekday of the session date (the session closes at 24:00 UTC, so the Friday session's close is the price at 00:00 UTC Saturday). The Sunday decision needs closes at Friday and Sunday, which are 2 sessions apart. On Monday sessions return weight 0. If PAXG history is short at the start, return 0. Weights are 0 on all other days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekend-token-drift-paxg-bugan-2026 --match yes` (or `--match no --note "..."`)
