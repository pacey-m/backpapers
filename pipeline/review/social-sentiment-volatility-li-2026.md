# Social Media Investor Sentiment as a Short-Term Volatility Predictor (`social-sentiment-volatility-li-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Models of Securities Market and Behavioral Investment (Yanjin Li, 2026). https://doi.org/10.54097/etffe242
- Found by: openalex (`doi:10.54097/etffe242`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is investor sentiment extracted from social-media text with machine learning. No free daily price series carries that information, and the abstract gives no price-based rule to approximate it.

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
      `python -m pipeline review social-sentiment-volatility-li-2026 --match yes` (or `--match no --note "..."`)
