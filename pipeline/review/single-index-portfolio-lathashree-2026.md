# Single Index Model Optimal Stock Portfolio (Excess Return-to-Beta Cut-off) (`single-index-portfolio-lathashree-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Risk-Return Analysis of Selected Indian Banking Stocks and Optimal Portfolio Selection Using Sharpe's Single Index Model (Lathashree B C, Manoj Kumara N V., 2026). https://doi.org/10.5281/zenodo.25597051
- Found by: openalex (`doi:10.5281/zenodo.25597051`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Sharpe's Single Index Model selection needs only past prices of stocks and a market index, so it can be tested. The paper's five Indian banks are replaced by the point-in-time S&P 500 members, and only the abstract was available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last session's close in each calendar month within the history window; the decision date is the 13th. ^IRX is quoted in percent; forward-fill it, and if it is missing altogether use Rf = 0. Slightly negative ^IRX values may be used as they are. Exclude SPY and ^IRX from the candidate columns. Do not fill missing stock month-end prices across months: a stock with any missing month-end is dropped. Break ties in the ranking by ticker name so the result is deterministic. If var_m is zero or there are fewer than 13 month-ends, return all zeros. Normalise the Z values only over the selected stocks, all of which should have Z > 0; clip tiny negative rounding values to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review single-index-portfolio-lathashree-2026 --match yes` (or `--match no --note "..."`)
