# Carry-Trade Risk Premium in Country Equity Markets (`carry-beta-karolyi-2021`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Is Currency Risk Priced in Global Equity Markets? (George Andrew Karolyi, Ying Wu, 2021). https://doi.org/10.1093/rof/rfaa026
- Found by: openalex (`doi:10.1093/rof/rfaa026`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract reports a priced carry-trade risk factor in global stock returns, which can be traded as a long-short sort on carry beta across US-listed country ETFs, with currency ETFs used to build the factors. It is a loose proxy, since the paper studies individual stocks in 46 countries and only the abstract was available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Sample prices by position from the end of the history frame (iloc[-1-5*k] for k = 0..104), then compute simple returns in chronological order. Return all-zero weights if fewer than 521 sessions are available, if any of the six currency ETFs is missing a sampled price, or if fewer than 9 country ETFs are eligible. Do not forward-fill missing prices beyond what the engine already provides. Use numpy.linalg.lstsq. Break ties by ticker name in alphabetical order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-beta-karolyi-2021 --match yes` (or `--match no --note "..."`)
