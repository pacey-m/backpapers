# Social Media NLP Sentiment Timing of Sector ETFs (`social-sentiment-sector-etf-kammoun-2026`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: Sentiment and Trading Performance: Natural Processing Sentiment and Exchange-Traded Funds (Manel Kammoun, Kouadio Olivier Mgbra, 2026). https://doi.org/10.3905/jfds.2026.029
- Found by: openalex (`doi:10.3905/jfds.2026.029`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is a sentiment index built by NLP from social media posts (with follower counts), and no free daily price series can stand in for it. The price-based strategy in the paper is only a comparison benchmark.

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
      `python -m pipeline review social-sentiment-sector-etf-kammoun-2026 --match yes` (or `--match no --note "..."`)
