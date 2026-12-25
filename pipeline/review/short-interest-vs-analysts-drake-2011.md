# Trade Against Analysts Using Short Interest (`short-interest-vs-analysts-drake-2011`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Should Investors Follow the Prophets or the Bears? Evidence on the Use of Public Information by Analysts and Short Sellers (Michael S. Drake, Lynn L. Rees, Edward P. Swanson, 2011). https://doi.org/10.2308/accr.00000006
- Found by: openalex (`doi:10.2308/accr.00000006`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy sorts stocks on short interest and analyst consensus recommendations. Neither can be derived from free daily price data, and no price-based proxy would test the same idea.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Only the abstract was available. It reports abnormal returns of 1.11% per month for the zero-investment strategy but no Sharpe ratio.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review short-interest-vs-analysts-drake-2011 --match yes` (or `--match no --note "..."`)
