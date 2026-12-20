# Stock Split Announcement Event Study (Indonesia) (`stock-split-announcement-putri-2020`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: THE EFFECT OF STOCK SPLIT ANNOUNCEMENT ON THE TRADING VOLUME ACTIVITY, ABNORMAL RETURN, AND BID ASK SPREAD (STUDY ON COMPANIES LISTED ON THE IDX FOR THE PERIOD OF 2015 - 2019) (Rimada Diamanta Putri Diamanta Putri, Pardomuan Sihombing, 2020). https://doi.org/10.38035/dijefa.v1i4.546
- Found by: openalex (`doi:10.38035/dijefa.v1i4.546`); text used: open-access PDF (https://dinastipub.org/DIJEFA/article/download/546/337), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an event study of stock split announcements on the Indonesia Stock Exchange. Its signal is the announcement date, which free daily adjusted prices do not carry, because Yahoo adjusts away the split. The market is also Indonesian, and the S&P 500 universe cannot supply split event dates.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review stock-split-announcement-putri-2020 --match yes` (or `--match no --note "..."`)
