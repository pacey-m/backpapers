# Twitter Sentiment and Abnormal Returns of Brazilian ADRs (`twitter-sentiment-brazil-adr-tufureti-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: BEYOND THE FEED: THE RELATIONSHIP BETWEEN TWITTER AND THE BEHAVIOR OF BRAZILIAN STOCKS (BEATRIZ AMARAL TUFURETI, Joyce Menezes da Fonseca Tonin, Julyerme Matheus Tonin, 2026). https://doi.org/10.22561/3h52gt82
- Found by: openalex (`doi:10.22561/3h52gt82`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is tweet sentiment from NLP on about 529,000 tweets, which no free daily price series can provide. It is an event study of abnormal returns around sentiment and tweet-volume peaks, not a price-based rule.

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
      `python -m pipeline review twitter-sentiment-brazil-adr-tufureti-2026 --match yes` (or `--match no --note "..."`)
