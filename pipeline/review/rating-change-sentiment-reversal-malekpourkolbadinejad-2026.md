# Credit Rating Downgrades Conditioned on Firm-Specific Sentiment (`rating-change-sentiment-reversal-malekpourkolbadinejad-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Credit Rating Changes and Stock Market Reaction:The Impact of Investor Sentiment (Soheila Malekpourkolbadinejad, Nikolaos Karampatsas, Christos P. Mavis, 2026). https://pureportal.coventry.ac.uk/en/publications/0f152c03-d9be-4184-9ea6-14521ba1d440
- Found by: openalex (`title:credit rating changes and stock market reaction the impact of investor sentiment`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy needs credit rating change announcements and a firm-specific investor sentiment measure, neither of which can be built from free daily prices. Only the abstract was available, and no price-only proxy would test the same idea.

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
      `python -m pipeline review rating-change-sentiment-reversal-malekpourkolbadinejad-2026 --match yes` (or `--match no --note "..."`)
