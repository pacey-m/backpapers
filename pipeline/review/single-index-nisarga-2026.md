# Single Index Model Optimal Stock Portfolio (`single-index-nisarga-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Risk-Return Analysis for Constructing an Optimal Portfolio of Indian Banking Stocks: An Application of Sharpe's Single Index Model (1Nisarga K J, 2Dr. Manoj Kumara N V, 2026). https://doi.org/10.5281/zenodo.25599548
- Found by: openalex (`doi:10.5281/zenodo.25599548`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The Single Index Model selection and weighting rule needs only past prices of stocks, a market index and a short-term rate. The paper's Indian bank stocks are mostly unavailable, so the same rule is tested on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end prices are the close on the last session of each calendar month; the decision date counts as the latest one. Do not forward-fill a stock that has no price at a month-end. Use the last non-missing ^IRX value up to the decision date; ^IRX is quoted in percent and may be slightly negative or near zero, which is fine. Exclude SPY and ^IRX from the candidate stocks. Break ties in the ranking by ticker name so results are deterministic. If the first-ranked stock has ratio > C_1 (always true when the ratio is positive), at least one stock is selected. Clip tiny negative Z values from rounding to 0 before normalising. Return zero weight for all names no longer selected.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review single-index-nisarga-2026 --match yes` (or `--match no --note "..."`)
