# ToneF: Managerial Caution vs Optimism Factor from MD&A Text (`tonef-managerial-sentiment-alamir-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: Pricing Managerial Sentiment (Amir Alamir, Akhil Shah, 2026). https://doi.org/10.2139/ssrn.7721978
- Found by: ssrn (`doi:10.2139/ssrn.7721978`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The ToneF factor ranks S&P 500 firms on sentence-level sentiment scores of MD&A filings from a finance-trained language model. That text data and model are not available as free daily price series, and no price proxy captures the signal.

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
      `python -m pipeline review tonef-managerial-sentiment-alamir-2026 --match yes` (or `--match no --note "..."`)
