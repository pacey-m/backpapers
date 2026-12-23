# Twitter-Based FOMC Asset Allocation (`fomc-tweet-allocation-azar-2016`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: The Wisdom of Twitter Crowds: Predicting Stock Market Reactions to FOMC Meetings via Twitter Feeds (Pablo Daniel Azar, Andrew W. Lo, 2016). https://doi.org/10.3905/jpm.2016.42.5.123
- Found by: openalex (`doi:10.3905/jpm.2016.42.5.123`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is the content of tweets that mention the Federal Reserve around FOMC meetings, and no free daily price series can stand in for that text data. Pre-FOMC drift strategies already exist in the library, but they do not use this signal.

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
      `python -m pipeline review fomc-tweet-allocation-azar-2016 --match yes` (or `--match no --note "..."`)
