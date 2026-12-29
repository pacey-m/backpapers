# Green F-Score Sorting of Polish Banks (`green-fscore-banks-poland-muszynski-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Green Value Investing in the Banking Sector: The Effectiveness of a Green F-Score Strategy in Poland as a CEE Case Study (Mateusz Muszyński, Krzysztof Podgórski, 2026). https://doi.org/10.3390/su182211732
- Found by: openalex (`doi:10.3390/su182211732`); text used: full text (https://www.mdpi.com/2071-1050/18/22/11732/pdf), read in memory, references and proofs removed (14,166 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The score ranking the banks is built from EU Taxonomy Green Asset Ratio disclosures and bank accounting figures (ROA, operating cash flow, cost-to-income), none of which can be derived from daily prices. The Warsaw bank shares would not be enough to rebuild the signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.6043, annual vol: None
- Where: Table 4 (p. 15), Green Leaders (score 7 or more), mean return t+1. This is a pooled average of 14 bank-year observations, not a compounded annual portfolio return. It includes an unannualised 155-day window for 2025 and is heavily influenced by PKO BP returns above 200% (median 22.10%). No Sharpe ratio or volatility is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review green-fscore-banks-poland-muszynski-2026 --match yes` (or `--match no --note "..."`)
