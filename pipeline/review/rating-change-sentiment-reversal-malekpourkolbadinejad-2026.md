# Credit Rating Downgrades Conditioned on Firm-Specific Social Media Sentiment (`rating-change-sentiment-reversal-malekpourkolbadinejad-2026`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Credit Rating Changes and Stock Market Reaction:The Impact of Investor Sentiment (Soheila Malekpourkolbadinejad, Nikolaos Karampatsas, Christos P. Mavis, 2026). https://pureportal.coventry.ac.uk/en/publications/0f152c03-d9be-4184-9ea6-14521ba1d440
- Found by: openalex (`title:credit rating changes and stock market reaction the impact of investor sentiment`); text used: full text (https://pure.coventry.ac.uk/ws/files/110185844/ssrn-4898885.pdf), read in memory, references and proofs removed (15,002 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy is triggered by S&P issuer rating downgrades and sorted by firm-level sentiment from PsychSignal's Twitter and StockTwits data. Neither can be computed or inferred from daily prices, and a price-based substitute would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rating-change-sentiment-reversal-malekpourkolbadinejad-2026 --match yes` (or `--match no --note "..."`)
