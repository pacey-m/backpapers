# Term Spread Timing of Stocks and Corporate Bonds (`termspread-timing-fama-1989`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Business conditions and expected returns on stocks and bonds (Eugene F. Fama, Kenneth R. French, 1989). https://doi.org/10.1016/0304-405x(89)90095-0
- Found by: openalex (`doi:10.1016/0304-405x(89)90095-0`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's predictors of stock and bond returns include the term spread, which can be computed from Yahoo Treasury yield indices, so a monthly timing rule on stock and corporate bond ETFs is testable. Only the abstract-level knowledge of this classic is available, so the trading rule is our own assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
^TNX and ^IRX are yield levels in percent; use their raw closes, not returns. Build the daily spread first, then take the last available value in each calendar month from the history passed in. The decision date is a month-end, so the current month is complete. The first month in the history window may be partial, but its last session is still a valid month-end value. ^IRX can be near zero or slightly negative, which needs no special handling. Return all-zero weights when there are fewer than 24 month-end values.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review termspread-timing-fama-1989 --match yes` (or `--match no --note "..."`)
