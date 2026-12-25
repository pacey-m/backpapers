# China Lead-Lag Spillover into Southeast Asian Stock Markets (`china-asean-spillover-ngo-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Return and volatility spillover across equity markets between China and Southeast Asian countries (Ngô Thái Hưng, 2019). https://doi.org/10.1108/jefas-10-2018-0106
- Found by: openalex (`doi:10.1108/jefas-10-2018-0106`); text used: abstract only (open-access PDF: HTTP 403 for https://www.emerald.com/insight/content/doi/10.1108/JEFAS-10-2018-0106/full/pdf?title=return-and-volatility-spillover-across-equity-markets-between-china-and-southeast-asian-countries)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports return linkage from China's stock market to four Southeast Asian markets, which can be turned into a daily lead-lag forecasting rule on country ETFs. Only the abstract was available and it states no trading rule, so the strategy is our own construction and a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Regression observation s pairs y = r_i[s] with x = (1, r_i[s-2], r_CN[s-2]). Take the latest 250 rows with all values present, ending at s = t. Use numpy.linalg.lstsq. If fewer than 250 valid rows are available, give that ETF weight 0. Do not forward-fill missing prices into artificial zero returns. ASHR must be in the universe with weight 0. Return the full target weights on every session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review china-asean-spillover-ngo-2019 --match yes` (or `--match no --note "..."`)
