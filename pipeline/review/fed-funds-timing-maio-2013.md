# Monetary Policy Timing: Stay Out of Equities When Short Rates Are Rising (`fed-funds-timing-maio-2013`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Don’t Fight the Fed! (Paulo F. Maio, 2013). https://doi.org/10.1093/rof/rft005
- Found by: openalex (`doi:10.1093/rof/rft005`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a market-timing rule driven by changes in the Fed funds rate, which can be approximated with the Yahoo 13-week T-bill yield (^IRX) as a signal and SPY as the traded asset.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.55, annual return: None, annual vol: None
- Where: Abstract: FFR-based market-timing Sharpe 0.55 versus 0.41 for buy-and-hold. The paper's own predictive-regression specification, not our binary rule.

## Notes from extraction to coding
^IRX is signal-only and its weight must always be 0. Use month-end values. If fewer than 13 month-ends are available, hold cash. Drop NaN ^IRX days and forward-fill to the month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fed-funds-timing-maio-2013 --match yes` (or `--match no --note "..."`)
