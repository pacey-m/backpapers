# Dynamic Momentum: Avoiding Momentum Crashes (Sector ETF Proxy) (`dynamic-momentum-daniel-2016`)

- Outcome: **published** on 2026-12-01 (AI-generated, unverified)
- Paper: Momentum crashes (Kent Daniel, Tobias J. Moskowitz, 2016). https://doi.org/10.1016/j.jfineco.2015.12.002
- Found by: openalex (`doi:10.1016/j.jfineco.2015.12.002`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0304405X16301490/pdf)
- Model: claude-opus-5-5
- Decision: replicate. The core idea, a cross-sectional momentum portfolio scaled by forecasts of its mean (cut in bear-market, high-volatility panic states) and its variance (recent realized volatility), can be computed from daily ETF prices. Only the abstract is available, and the paper uses individual stocks, so this is a loose proxy built on sector ETFs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use sessions for all lookbacks. To rebuild the base-portfolio daily returns over the last 126 sessions: find the month-end sessions in the price window that come before or inside those 126 sessions. At each such month-end, compute the ranking with the 252/21 rule using only data up to that date. Apply the resulting weights to the daily returns of the following sessions until the next month-end, inclusive. Then concatenate and keep the last 126 daily returns. Breaking ties in the ranking: sort by formation return, then by ticker alphabetically. If there are fewer than 252 + 126 sessions of history, or fewer than 504 + 1 sessions for the SPY indicator, return all-zero weights. The rolling median of SPY's 126-day variance uses the 252 values ending at t-1. Return 0 for SPY explicitly.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dynamic-momentum-daniel-2016 --match yes` (or `--match no --note "..."`)
