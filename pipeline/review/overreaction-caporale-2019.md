# Fading Unusually Large Weekly Moves Across Markets (`overreaction-caporale-2019`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Long-term price overreactions: are markets inefficient? (Guglielmo Maria Caporale, Luis A. Gil‐Alana, Alex Plastun, 2019). https://doi.org/10.1007/s12197-018-9464-8
- Found by: openalex (`doi:10.1007/s12197-018-9464-8`); text used: abstract only (open-access PDF: GET https://link.springer.com/content/pdf/10.1007/s12197-018-9464-8.pdf failed: HTTP Error 503: Backend is unhealthy)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a price-only rule (trade after unusually large weekly or monthly moves in commodities, US stocks and currencies), which can be tested on CME futures with daily data. The full text was unavailable, so the trigger and holding details are standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group daily closes by calendar week (for example a W-FRI period), taking the last non-NaN close per market, and do not count empty weeks. The decision date is the last session of the current week, so the last group is the current week. You need at least 54 weekly closes (53 returns: 52 prior plus the current one). Always return a weight for all seven markets, using 0 where there is no signal or the data is missing. Compare with strict inequalities. Use returns only, never price levels.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review overreaction-caporale-2019 --match yes` (or `--match no --note "..."`)
