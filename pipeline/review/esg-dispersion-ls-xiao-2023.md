# ESG Rating Dispersion Long-Short in Chinese Stocks (`esg-dispersion-ls-xiao-2023`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: ESG Rating Dispersion and Expected Stock Return in China (Xinrong Xiao, Xu Liu, Jian Liu, 2023). https://doi.org/10.1080/1540496x.2023.2223933
- Found by: openalex (`doi:10.1080/1540496x.2023.2223933`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/1540496X.2023.2223933?needAccess=true&role=button)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the disagreement between several ESG rating providers for each Chinese A-share stock. No free daily price series carries that, and a price-based proxy would not test the paper's idea.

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
      `python -m pipeline review esg-dispersion-ls-xiao-2023 --match yes` (or `--match no --note "..."`)
