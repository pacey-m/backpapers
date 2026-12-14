# Overnight Drift in Equity Index (JSE Gap Proxy) (`overnight-drift-jse-bolton-2026`)

- Outcome: **published** on 2026-12-14 (AI-generated, unverified)
- Paper: Opening price gaps in the JSE All Share Index: overnight drift and tests of calendar effects (Louis Bolton, Saralees Nadarajah, 2026). https://doi.org/10.1080/23322039.2026.2772143
- Found by: openalex (`doi:10.1080/23322039.2026.2772143`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/23322039.2026.2772143?needAccess=true)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's tradable idea is an overnight holding strategy (buy at the close, sell at the next open) on the JSE All Share Index. The engine's intraday mode can test the same overnight drift on a liquid US ETF proxy, since the JSE index and its data are not available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Intraday strategy with two decision times per day: 'close-1' (enter long) and the first open decision (exit). If the engine only supports daily bars with a close decision, the equivalent is holding from the close to the next open. The first decision of the day should flatten the positions held overnight. Do not hold positions during the day. EZA may have thin volume at the open, so use the first available bar.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: interface: decision time 09:30 is outside 09:31-16:00 (regular trading hours, US Eastern)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review overnight-drift-jse-bolton-2026 --match yes` (or `--match no --note "..."`)
