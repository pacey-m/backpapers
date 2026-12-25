# Long-Run Reversal Across Futures Markets (`longrun-reversal-futures-debondt-1985`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Does the Stock Market Overreact? (Werner F. M. De Bondt, Richard H. Thaler, 1985). https://doi.org/10.1111/j.1540-6261.1985.tb05004.x
- Found by: openalex (`doi:10.2307/2327804#long-run-reversal-across-futures-markets`); text used: abstract only (no open full text)
- One of several strategies in this paper: Long-run reversal across futures markets: At each month-end, rank CME futures (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F) by their return over about the past 30 months. Go long the bottom third and short the top third in equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The long-run reversal idea (past losers beat past winners over multi-year horizons) can be tested across CME futures using only daily settlement prices. It differs from the main entry in its instruments, which span several asset classes instead of individual stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end prices from the history passed in: group by calendar month and take the last non-NaN close in each month, with the decision date as the current month-end. Compare the current month with the month 30 calendar months earlier, which needs 31 monthly observations (about 650 sessions, within the history window). A market with a missing value at either end is ineligible. Break ties deterministically by the order of the universe list, for example with a stable sort. Make sure floating-point rounding does not push gross exposure above 2 (for example, shrink by a factor of 0.999999 if needed).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review longrun-reversal-futures-debondt-1985 --match yes` (or `--match no --note "..."`)
