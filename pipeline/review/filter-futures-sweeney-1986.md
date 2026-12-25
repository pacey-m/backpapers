# 2% Filter Rule on Commodity and Treasury Futures (`filter-futures-sweeney-1986`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Beating the Foreign Exchange Market (Richard J. Sweeney, 1986). https://doi.org/10.1111/j.1540-6261.1986.tb04497.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1986.tb04497.x#filter-rule-on-commodity-and-bond-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Filter rule on commodity and bond futures: Daily 2% price filter, long after a rise from the latest low and short after a fall from the latest high, equal weights with gross exposure 1, on CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, ZN=F and ZB=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A price filter rule needs only daily closes, so it can be tested directly on the listed commodity and Treasury futures. It applies the paper's signal to different asset classes from the currency entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute states for the whole visible window in one loop and keep the state at the last and second-to-last rows of the price frame. A missing close on a date leaves that market's state unchanged. The prices are back-adjusted, so apply the 2% thresholds as ratios of the series. If a close is zero or negative, or a running extreme would be, skip that observation (leave state and extremes unchanged). 'Holds no positions yet' means current weights are all zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review filter-futures-sweeney-1986 --match yes` (or `--match no --note "..."`)
