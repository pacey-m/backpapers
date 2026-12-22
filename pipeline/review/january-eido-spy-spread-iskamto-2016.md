# January Effect in Indonesia: EIDO minus SPY Spread (`january-eido-spy-spread-iskamto-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Anomaly Pasar Pada Bursa Efek Indonesia (Dedi Iskamto, 2016). https://jtmb.ejournal.unri.ac.id/index.php/JTMB/article/download/3013/2945
- Found by: openalex (`title:anomaly pasar pada bursa efek indonesia`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes tests for a January effect and monthly seasonality on Indonesian stocks. That can be traded with the EIDO Indonesia ETF, here hedged against SPY to differ from the existing long-only January entries.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On each month-end decision date, if the date is in December, target EIDO +0.5 and SPY -0.5. If it is in January, target 0 for both. In every other month, 0 for both. Use the decision date's calendar month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-eido-spy-spread-iskamto-2016 --match yes` (or `--match no --note "..."`)
