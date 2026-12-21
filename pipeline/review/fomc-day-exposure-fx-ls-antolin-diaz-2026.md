# FOMC-Day-Only G10 Currency Exposure Long-Short (`fomc-day-exposure-fx-ls-antolin-diaz-2026`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: U.S. Interest Rate Surprises and Currency Returns (Juan Antolín-Díaz, Gino Cenedese, Shangqi Han, Lucio Sarno, 2026). https://doi.org/10.1093/rfs/hhag109
- Found by: openalex (`doi:10.1093/rfs/hhag109#fomc-day-only-exposure-long-short`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/advance-article-pdf/doi/10.1093/rfs/hhag109/74821258/hhag109.pdf)
- One of several strategies in this paper: FOMC-day-only exposure long-short: Same G10 currency exposure sort (long top-3, short bottom-3 FOMC-window betas), but held only from the close of each FOMC announcement day to the next weekday's close, with no positions otherwise; uses daily rebalancing on the forex calendar.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available, but it describes a long-short G10 currency strategy sorted on exposure to US monetary policy, held around FOMC days. That can be approximated with daily G10 currency pairs and a hard-coded FOMC calendar.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use a hard-coded list of FOMC dates. If a date is not a session, use the next session. Return all-zero weights on non-event days. Compute the dollar factor excluding the currency itself. Skip the event if fewer than 200 days of history are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fomc-day-exposure-fx-ls-antolin-diaz-2026 --match yes` (or `--match no --note "..."`)
