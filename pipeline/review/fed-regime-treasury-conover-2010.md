# Monetary Policy Regime Timing of Long Treasuries (`fed-regime-treasury-conover-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Is Now the Time to Add Commodities to Your Portfolio? (C. Mitchell Conover, Gerald R. Jensen, Robert R. Johnson, Jeffrey M. Mercer, 2010). https://doi.org/10.3905/joi.2010.19.3.010
- Found by: openalex (`doi:10.3905/joi.2010.19.3.010#monetary-regime-treasury-timing`); text used: abstract only (no open full text)
- One of several strategies in this paper: Monetary-regime Treasury timing: The same T-bill-based policy regime applied to long Treasuries (TLT, with ^IRX as the signal): long TLT while policy is easing and short TLT while it is tightening, evaluated monthly. This extends the paper's signal to bonds and is not a test made in the paper.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The policy-regime signal can be computed from the 13-week T-bill yield (^IRX) and traded with TLT on daily closes. It is a long/short Treasury timing rule, distinct from the main commodity allocation entry, although it extends the paper's signal to an asset the paper did not test this way.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end values by grouping the ^IRX series (forward-filled, NaNs dropped) by calendar year-month and taking the last value. The six-month difference is between entries six positions apart in that monthly series. The first month in the window may be partial, but its last value is still a valid month-end. Do not require the yield to be positive, since it can be near zero or slightly negative. Use a small tolerance (for example 1e-9) in the >= 0.25 and <= -0.25 comparisons. Recompute the regime from the window on each call without storing state. If TLT has no price on the decision date, return weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fed-regime-treasury-conover-2010 --match yes` (or `--match no --note "..."`)
