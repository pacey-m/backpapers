# Buy IPOs at Offer Price and Sell on First Listing Day (Indian BSE IPOs) (`ipo-underpricing-offer-buy-bansal-2012`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Determinants of IPOs Initial Return: Extreme Analysis of Indian Market (Rohit Bansal, Ashu Khanna, 2012). https://doi.org/10.4236/jfrm.2012.14012
- Found by: openalex (`doi:10.4236/jfrm.2012.14012`); text used: open-access PDF (https://www.scirp.org/journal/PaperDownload.aspx?paperID=26329), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a cross-sectional regression of Indian (BSE) IPO first-day underpricing on firm and issue characteristics. It needs IPO offer prices, prospectus data, subscription levels and ownership structure, none of which are available as free daily price series, and it gives no tradable rule beyond buying at the offer price, which retail investors cannot do at will.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: No Sharpe ratio reported. The paper finds an average first-day underpricing of about 50%, and the abstract's explanatory power is R-squared 0.44 (regression, not a trading return).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ipo-underpricing-offer-buy-bansal-2012 --match yes` (or `--match no --note "..."`)
