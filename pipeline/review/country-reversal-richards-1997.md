# Long-Term Winner-Loser Reversal in National Stock Markets (`country-reversal-richards-1997`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Winner-Loser Reversals in National Stock Market Indices: Can They be Explained? (Anthony J. Richards, 1997). https://doi.org/10.1111/j.1540-6261.1997.tb02755.x
- Found by: openalex (`doi:10.2307/2329478`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes long-term winner-loser reversals across 16 national stock indices, which can be tested directly with liquid single-country ETFs as a loser-minus-winner portfolio.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Get month-end prices by taking the last available close in each calendar month of the history window (the decision date is the last session of its month). The price 32 months earlier is the 33rd month-end counting back, with the current one as the first. Do not require the first, possibly partial, month of the window unless it is that 33rd month-end; its last close is still a valid month-end price. Select losers and winners from one sorted list so the two groups never overlap.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-reversal-richards-1997 --match yes` (or `--match no --note "..."`)
