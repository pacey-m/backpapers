# Small-vs-Large Style Rotation on Monetary Policy Easing (`style-rotation-policy-easing-maio-2013`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Don’t Fight the Fed! (Paulo F. Maio, 2013). https://doi.org/10.1093/rof/rft005
- Found by: openalex (`doi:10.1093/rof/rft005#style-rotation-on-policy-easing`); text used: abstract only (no open full text)
- One of several strategies in this paper: Style rotation on policy easing: Monthly, long IWM and short SPY when ^IRX is below its 12-month average of month-end values, and long SPY and short IWM when it is above, trading small-minus-large style rotation.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but the style-rotation rule is specified well enough to implement: the 13-week T-bill yield (^IRX) stands in for the Fed funds rate, and IWM and SPY are traded as a long-short pair. It uses a different signal and instruments from the market-timing entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
^IRX is a yield in percent, not a price, so compare it to its average without computing returns. Take the last available ^IRX value on or before each month-end session. Forward-fill if a day is missing. Never trade ^IRX (weight 0). If fewer than 12 month-ends of ^IRX are available, return all-zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review style-rotation-policy-easing-maio-2013 --match yes` (or `--match no --note "..."`)
