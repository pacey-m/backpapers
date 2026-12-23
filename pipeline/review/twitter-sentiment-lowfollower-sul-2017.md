# Twitter Sentiment from Low-Follower Users Predicts Stock Returns (`twitter-sentiment-lowfollower-sul-2017`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Trading on Twitter: Using Social Media Sentiment to Predict Stock Returns (Hong Kee Sul, Alan R. Dennis, Lingyao Yuan, 2017). https://doi.org/10.1111/deci.12229
- Found by: openalex (`doi:10.1111/deci.12229`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the cumulative sentiment of 2.5 million tweets about S&P 500 firms, split by author follower count and retweet status. No free daily price series can supply or approximate that text data.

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
      `python -m pipeline review twitter-sentiment-lowfollower-sul-2017 --match yes` (or `--match no --note "..."`)
