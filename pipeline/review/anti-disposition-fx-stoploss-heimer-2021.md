# Anti-Disposition FX Trend with Loss-Cutting Stops (`anti-disposition-fx-stoploss-heimer-2021`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Biased by Choice: How Financial Constraints Can Reduce Financial Mistakes (Rawley Z. Heimer, Alex Imas, 2021). https://doi.org/10.1093/rfs/hhab073
- Found by: openalex (`doi:10.1093/rfs/hhab073`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is about retail FX traders' disposition effect and leverage limits, which is not a signal. The abstract's behavioural point can still be turned into a testable rule: the opposite of the disposition effect, cutting losers quickly and letting winners run, applied to G10 currency pairs. This is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track entry price per pair. Blocked state clears when the 60-day signal sign differs from the sign at the time of the stop. Return 'no change' on days without signals. On the first decision date, open positions per the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review anti-disposition-fx-stoploss-heimer-2021 --match yes` (or `--match no --note "..."`)
