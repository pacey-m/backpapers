# Shareholder Payout and Share Issuance Sorts in Korean Stocks (`shareholder-yield-sung-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: An Empirical Investigation of Comprehensive Shareholder Payout Factors in the Korean Stock Market: A Stepwise Analysis from Dividend Yield to Shareholder Yield (성상현, Minseop Shin, Hyung-Koo Kang, 2026). https://doi.org/10.26845/kjfs.2026.12.55.6.475
- Found by: openalex (`doi:10.26845/kjfs.2026.12.55.6.475`); text used: full text (https://www.e-kjfs.org/upload/pdf/KJFS-2026-12-55-6-475.pdf), read in memory, references and proofs removed (8,811 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper sorts Korean KOSPI and KOSDAQ stocks on yearly dividend, buyback, share-issuance and debt-change yields. These need company accounting data for a market outside the engine's universe, and adjusted daily closes cannot reconstruct them.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0609, annual vol: 0.1223
- Where: Table 2, Panel D (ISSUE), equal-weighted Q5-Q1 column: annualised mean -6.09% and standard deviation 12.23%, 2005-07 to 2026-02. The return's sign is reversed here to match the long-low, short-high issuance trade. The paper reports no Sharpe ratio.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review shareholder-yield-sung-2026 --match yes` (or `--match no --note "..."`)
