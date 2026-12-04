# News-Day Trading on Insider-Trading Indicator Words in WSJ Articles (`iit-words-news-chen-2026`)

- Outcome: **not_replicable** on 2026-12-04 (AI-generated, unverified)
- Paper: Investigating the interaction effect between sentiment and attention on the United States stock market via a trading strategy using words indicating insider trading (Yao‐Tsung Chen, Cheng-Yen Yu, Jun-Gu Chen, 2026). https://doi.org/10.1007/s12197-026-09798-2
- Found by: openalex (`doi:10.1007/s12197-026-09798-2`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s12197-026-09798-2.pdf), read in memory
- Model: claude-opus-5-5
- Decision: not_replicable. The trading signal comes from a random-forest classifier applied to Wall Street Journal article text, trained on 1997-2015 news and conditioned on firm-specific news release dates. Neither the news corpus nor the news-event dates can be derived from free daily ETF or index prices.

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
      `python -m pipeline review iit-words-news-chen-2026 --match yes` (or `--match no --note "..."`)
