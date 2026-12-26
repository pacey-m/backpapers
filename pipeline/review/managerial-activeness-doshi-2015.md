# Mutual Fund Activeness Measured Against Value Weights (`managerial-activeness-doshi-2015`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: Managerial Activeness and Mutual Fund Performance (Hitesh Doshi, Redouane Elkamhi, Mikhail Simutin, 2015). https://doi.org/10.1093/rapstu/rav005
- Found by: openalex (`doi:10.1093/rapstu/rav005`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/raps/article-pdf/5/2/156/24404429/rav005.pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy ranks mutual funds by how far their reported stock holdings depart from value weights. This needs historical fund portfolio holdings, which no free daily price series can provide or approximate.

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
      `python -m pipeline review managerial-activeness-doshi-2015 --match yes` (or `--match no --note "..."`)
