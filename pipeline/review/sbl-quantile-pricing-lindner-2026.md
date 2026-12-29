# Fill-Probability Fee Quoting for Taiwan Securities Lending (`sbl-quantile-pricing-lindner-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Multi-Horizon Quantile Forecasting and Game-Theoretic Rate Pricing for Taiwan Securities Borrowing and Lending (Henrik Lindner, 2026). https://doi.org/10.6084/m9.figshare.35234416
- Found by: openalex (`doi:10.6084/m9.figshare.35234416`); text used: full text (https://figshare.com/articles/preprint/Multi-Horizon_Quantile_Forecasting_and_Game-Theoretic_Rate_Pricing_for_Taiwan_Securities_Borrowing_and_Lending/35234416/1/files/72282757.pdf), read in memory, references and proofs removed (691 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy sets the fee a lender asks when lending Taiwan shares, using TWSE securities-lending transaction records and margin balances. Our data holds neither, and daily closing prices cannot show what fee was paid or whether a quote would have been filled.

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
      `python -m pipeline review sbl-quantile-pricing-lindner-2026 --match yes` (or `--match no --note "..."`)
