# G10 Currency Momentum (3-Month Winners minus Losers) (`fx-momentum-accominotti-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: If You're So Smart: John Maynard Keynes and Currency Speculation in the Interwar Years (Olivier Accominotti, David Chambers, 2016). https://doi.org/10.1017/s0022050716000589
- Found by: openalex (`doi:10.1017/s0022050716000589#g10-currency-momentum`); text used: abstract only (open-access PDF unreadable or too short)
- One of several strategies in this paper: G10 currency momentum: Monthly, rank the nine G10 currencies versus USD by trailing 3-month return; long the top 3 and short the bottom 3 pairs, equal-weighted, using the ECB daily reference rates.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Cross-sectional currency momentum needs only daily G10 exchange rates, which the engine supports directly. Only the abstract is available, so the 3-month, top-3 minus bottom-3 specification is implemented as assigned, with the other details filled by standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Invert the USD-base pairs before computing returns, and flip the sign of their weights. Resample to calendar months with the last non-missing close; the decision date's own month counts as the current month-end. Break ties deterministically (stable sort in the listed instrument order). Make sure floating-point rounding does not push gross exposure above 2 (for example use a per-position weight of 1/3 and, if the engine checks strictly, scale by 0.999999). Return all nine pairs, with zeros for the middle three, so old positions are closed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-momentum-accominotti-2016 --match yes` (or `--match no --note "..."`)
