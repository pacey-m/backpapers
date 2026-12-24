# Internal Bar Strength Mean Reversion on QQQ (`ibs-qqq-reversion-lopresti-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Mean Reversion Meets Trend: A Two-Strategy Portfolio with Crisis Protection (Ferdinando Lo Presti, 2026). https://doi.org/10.2139/ssrn.7816561
- Found by: ssrn (`doi:10.2139/ssrn.7816561`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives a precise rule: buy QQQ when its Internal Bar Strength is in the bottom 20% of the day's range and sell at the first up close. The 1-minute intraday data can build the day's high and low, so I replicate this leg and list the TSMOM sleeve separately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract reports Sharpe 0.99 for the combined portfolio only, not the IBS leg.

## Notes from extraction to coding
Build the session's H and L from 1-minute bars from 09:30 through 15:59. Track the position state across days (entry date matters because there is no exit on the entry day). Previous close means the prior session's 16:00 close. If the data lacks the last minute, use the last available bar.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ibs-qqq-reversion-lopresti-2026 --match yes` (or `--match no --note "..."`)
