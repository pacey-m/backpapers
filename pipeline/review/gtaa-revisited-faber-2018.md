# Tactical Asset Allocation Revisited: 10-Month Trend Filter on Five Asset Classes (`gtaa-revisited-faber-2018`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Practical Applications of A Quantitative Approach to Tactical Asset Allocation Revisited 10 Years Later (Meb Faber, 2018). https://doi.org/10.3905/pa.6.1.279
- Found by: openalex (`doi:10.3905/pa.6.1.279`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a monthly trend-timing rule over five asset classes that liquid ETFs can test directly. Only the abstract is available, so the moving-average details are standard assumptions taken from the author's original version of the model.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last available close in each calendar month of the history passed in; the decision date is the current month-end. If an ETF has fewer than 10 month-end observations, give it weight 0. Return weights for all five tickers at every rebalance.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gtaa-revisited-faber-2018 --match yes` (or `--match no --note "..."`)
