# Same-Half-Hour Return Continuation in Sector ETFs (`halfhour-periodicity-murphy-2017`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: SHORT‐TERM RETURN PREDICTABILITY AND REPETITIVE INSTITUTIONAL NET ORDER ACTIVITY (Dermot Murphy, Ramabhadran S. Thirumalai, 2017). https://doi.org/10.1111/jfir.12131
- Found by: openalex (`doi:10.1111/jfir.12131`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The trader-identity order flow is proprietary, but the return pattern it explains (a half-hour's return predicting the same half-hour on later days) can be tested with free intraday prices on liquid ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision times are "15:29" and "close-1". At 15:29 today's later bars do not exist, so use only prior sessions. Identify full sessions as those that have a bar ending at 16:00. On early-close days, return zero weights or no change at both times (the book is already flat). The 15:00-15:30 bar close is the price at 15:30.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review halfhour-periodicity-murphy-2017 --match yes` (or `--match no --note "..."`)
