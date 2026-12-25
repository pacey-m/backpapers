# Delayed Reversal of Past Winners and Losers across Country Indices (`country-delayed-reversal-bhojraj-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Macromomentum: Returns Predictability in International Equity Indices* (Sanjeev Bhojraj, Bhaskaran Swaminathan, 2006). https://doi.org/10.1086/497416
- Found by: openalex (`doi:10.1086/497416#country-index-delayed-reversal`); text used: abstract only (no open full text)
- One of several strategies in this paper: Country index delayed reversal: On the same country ETFs, monthly: average the 6-month-formation cohorts formed 12 to 24 months ago, going long their bottom-quarter losers and short their top-quarter winners, to capture the reversal the paper finds in years two and three after formation.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The delayed reversal in country index returns can be tested with monthly closes of US-listed country ETFs. It uses formation windows 12 to 24 months old, so its signal is separate from recent-return momentum.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last available close in each calendar month of the history window. The deepest cohort (k=24) needs the month-end 30 months before t, which is 31 month-ends including t and fits within about 700 sessions. The first month in the window may be partial, but its last close is still a valid month-end. Skip any cohort whose month-ends are not in the window. Do not forward-fill prices for an ETF before it was listed. Always average over the number of valid cohorts, and return an explicit zero for ETFs with no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-delayed-reversal-bhojraj-2006 --match yes` (or `--match no --note "..."`)
