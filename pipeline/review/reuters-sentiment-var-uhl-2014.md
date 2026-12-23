# Reuters News Sentiment VAR Trading on the Dow Jones (`reuters-sentiment-var-uhl-2014`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Reuters Sentiment and Stock Returns (Matthias Uhl, 2014). https://doi.org/10.1080/15427560.2014.967852
- Found by: openalex (`doi:10.1080/15427560.2014.967852`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a sentiment score computed from millions of Reuters news articles, which no free daily price series can provide even approximately. Only the abstract was available, and it names no price-based rule to fall back on.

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
      `python -m pipeline review reuters-sentiment-var-uhl-2014 --match yes` (or `--match no --note "..."`)
