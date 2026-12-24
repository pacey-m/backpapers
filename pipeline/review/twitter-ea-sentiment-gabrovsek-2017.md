# Short Dow Stocks on Negative Twitter Sentiment Before After-Close Earnings (`twitter-ea-sentiment-gabrovsek-2017`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Twitter sentiment around the Earnings Announcement events (Peter Gabrovšek, Darko Aleksovski, Igor Mozetič, Miha Grćar, 2017). https://doi.org/10.1371/journal.pone.0173151
- Found by: openalex (`doi:10.1371/journal.pone.0173151`); text used: open-access PDF (https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0173151&type=printable), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The only tradable rule in the paper shorts stocks whose Twitter sentiment is negative on the day before an after-close earnings announcement. It needs labelled tweet sentiment and earnings announcement dates and timings, and no free daily price series supplies either, even approximately.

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
      `python -m pipeline review twitter-ea-sentiment-gabrovsek-2017 --match yes` (or `--match no --note "..."`)
