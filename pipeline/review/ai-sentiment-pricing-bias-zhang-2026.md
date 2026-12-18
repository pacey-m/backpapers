# AI-Recognised Investor Sentiment and Short-Horizon Pricing Bias (`ai-sentiment-pricing-bias-zhang-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Research on AI Driven Investor Sentiment Recognition Mechanism and Dynamic Impact on Asset Pricing Bias (Wenjia Zhang, 2026). https://doi.org/10.54254/2755-2721/2026.39247
- Found by: openalex (`doi:10.54254/2755-2721/2026.39247`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal is investor sentiment classified from social-media posts and company announcements by a FinBERT-Transformer model. No free daily price series can supply that text data, so the strategy cannot be approximated from prices.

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
      `python -m pipeline review ai-sentiment-pricing-bias-zhang-2026 --match yes` (or `--match no --note "..."`)
