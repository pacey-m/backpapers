# Bid-Ask Spread Premium (Close-Based Spread Estimate) (`bid-ask-spread-amihud-1986`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Asset pricing and the bid-ask spread (Yakov Amihud, Haim Mendelson, 1986). https://doi.org/10.1016/0304-405x(86)90065-6
- Found by: openalex (`doi:10.1016/0304-405x(86)90065-6`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/0304405X86900656/pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper predicts that expected returns rise with the relative bid-ask spread. Quoted spreads are not available, but Roll's estimator approximates the spread from daily closes, so a long wide-spread, short narrow-spread portfolio of S&P 500 stocks can be tested as a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take the last 253 rows of the price window, keep only the columns that are current members with no missing values in those rows, and compute returns without forward filling. Compute c as sum((x - mean(x)) * (y - mean(y))) / (251 - 1), where x = adjusted returns for days 2..252 and y = adjusted returns for days 1..251. Early in the backtest (prices from 2016) there are enough sessions for the 253-close window by 2018. Make sure the absolute weights sum to 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bid-ask-spread-amihud-1986 --match yes` (or `--match no --note "..."`)
