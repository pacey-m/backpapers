# Post-Earnings Drift Proxy: Announcement-Jump Continuation in S&P 500 Stocks (`pead-price-jump-proxy-fink-2020`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: A review of the Post-Earnings-Announcement Drift (Josef Fink, 2020). https://doi.org/10.1016/j.jbef.2020.100446
- Found by: openalex (`doi:10.1016/j.jbef.2020.100446`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S2214635020303750/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a literature review of post-earnings-announcement drift. Earnings surprises and dates are not in free price data, so I test the drift with a price-only proxy: the largest abnormal-return jump in the recent window stands in for the earnings surprise. Confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only members' closes available on the decision date. Drop stocks with missing data in the windows. Excess return is the stock's return minus the cross-sectional mean return over that day's available stocks. If the event day is the last session, use a 1-day signal. Long weights sum to +0.5 and short weights to -0.5 (gross 1.0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pead-price-jump-proxy-fink-2020 --match yes` (or `--match no --note "..."`)
