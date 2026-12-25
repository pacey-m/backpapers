# Weekly Contrarian Stock Reversal (`weekly-reversal-lehmann-1990`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Fads, Martingales, and Market Efficiency (Bruce N. Lehmann, 1990). https://doi.org/10.2307/2937816
- Found by: openalex (`doi:10.2307/2937816`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The classic weekly contrarian rule (buy last week's losers, sell last week's winners) needs only daily closes, so it can be tested on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Find the previous week's last session as the latest index date whose ISO (year, week) differs from that of the decision date; do not use a fixed 5-session lag, because of holidays. Do not forward-fill missing prices. Compute the average and the deviations only over valid stocks. If the sum of absolute deviations is zero, hold nothing. To avoid breaching the gross limit of 2 through floating-point rounding, multiply the final weights by 0.9999. Return zero (or omit) for every non-selected ticker so old positions are closed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekly-reversal-lehmann-1990 --match yes` (or `--match no --note "..."`)
