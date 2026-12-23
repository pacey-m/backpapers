# Stock Dividend Announcement Reaction in Nigeria (`stock-dividend-event-nigeria-campbell-2011`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: The stock market reaction to stock dividends in Nigeria and their information content (Kevin Campbell, Chijioke Ohuocha, 2011). https://doi.org/10.1108/03074351111113333
- Found by: openalex (`doi:10.1108/03074351111113333`); text used: open-access PDF (http://dspace.stir.ac.uk/bitstream/1893/9747/1/Stock_market_reaction_to_bonusissues_in_Nigeria.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an event study of stock dividend (bonus issue) announcements on the Nigerian Stock Exchange. It needs announcement dates, Nigerian single-stock prices and earnings and dividend data, none of which is available from free Yahoo daily series. It also finds no usable tradable signal.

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
      `python -m pipeline review stock-dividend-event-nigeria-campbell-2011 --match yes` (or `--match no --note "..."`)
