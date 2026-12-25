# Multi-Horizon Price Extrapolation, Long-Short S&P 500 (`price-extrapolation-huang-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Snapshots of Extrapolation: Price versus Value (Derived from original PMR research written by Dashan Huang, Huacheng Zhang, Guofu Zhou, and Yingzi Zhu using AI and an editor, 2026). https://doi.org/10.3905/snp.2026.jpm.066
- Found by: openalex (`doi:10.3905/snp.2026.jpm.066#price-extrapolation-long-short-s-p-500`); text used: abstract only (no open full text)
- One of several strategies in this paper: Price extrapolation long-short (S&P 500): The price-based comparison signal: at each month-end, pool each S&P 500 member's past price trends over several horizons (moving averages up to about 500 sessions) into a cross-sectional return forecast from past regressions, then go long the top tenth and short the bottom tenth. Only the abstract is available, so the horizons and weighting would be assumptions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The price-based comparison signal needs only daily closes of individual stocks, so it can be built on the point-in-time S&P 500. It uses a different input from the fundamentals-based main entry, and only the abstract is available, so the details are assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-ends are found from the index of the price window; the current row is the decision date. 12 periods need 13 month-ends, the earliest of which needs 200 prior closes (about 460 sessions in total). Do not forward-fill missing closes for the eligibility test. Use numpy.linalg.lstsq for each regression. The seven variables are highly collinear, which lstsq handles; do not standardise or winsorise them. A stock missing the later month-end close is dropped from that regression. Break ranking ties by ticker name so the result is deterministic. Make sure floating-point rounding does not push gross exposure above 2 (for example, scale by 0.999999 if needed).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review price-extrapolation-huang-2026 --match yes` (or `--match no --note "..."`)
