# Treasury Duration Timing on Professional Forecasters' Macro Outlook (`spf-macro-duration-yu-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Treasury Macro Lab: What drove Treasury losses, and which hedges helped? (Yu, 2026). https://doi.org/10.6084/m9.figshare.35528314.v1
- Found by: openalex (`doi:10.6084/m9.figshare.35528314.v1#survey-macro-duration-timing-strategy-b`); text used: full text (https://figshare.com/articles/preprint/Untitled_Item/35528314/1/files/73180396.pdf), read in memory
- One of several strategies in this paper: Survey macro duration timing (Strategy B): Target duration of 6 + 4 × the average of three signs from Philadelphia Fed SPF forecasts (higher projected unemployment, CPI inflation forecast below 2.5%, lower projected bill rates), using 2Y, 5Y and 10Y Treasuries and updating on survey releases.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. Strategy B is set entirely by Philadelphia Fed Survey of Professional Forecasters projections for unemployment, CPI inflation and bill rates. The engine has only prices and currency rates, and any price-based substitute would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.46, annual return: -0.0388, annual vol: None
- Where: Page 1, table 'Evaluation window, 2022–2025', row 'B Macro': Sharpe -0.46 and CAGR -3.88%, after financing and trading costs.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review spf-macro-duration-yu-2026 --match yes` (or `--match no --note "..."`)
