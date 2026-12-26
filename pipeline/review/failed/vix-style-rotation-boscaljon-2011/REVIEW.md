# VIX-Timed Value versus Growth Rotation (`vix-style-rotation-boscaljon-2011`)

- Outcome: **failed** on 2026-12-26 (AI-generated, unverified)
- Paper: Market timing using the VIX for style rotation (Brian Boscaljon, Greg Filbeck, Xin Jessica Zhao, 2011). https://doi.org/10.61190/fsr.v20i1.4689
- Found by: openalex (`doi:10.61190/fsr.v20i1.4689`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal needs only daily VIX closes, and value and growth style indices have long-lived liquid ETF proxies. Only the abstract is available, so the thresholds and holding period are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The function can be stateless: build the signal series over the available history, then find the latest nonzero signal within the last 30 rows. Compute the previous session's direction the same way (window ending at t-1) and return no change if it equals today's. On the first decision date of the backtest, set the current target even if it matches yesterday's direction (for example when no position is held but the target is not flat). Forward-fill missing VIX values on NYSE sessions. Require a full 75 VIX observations before a signal is valid. A signal exactly at the threshold counts.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-style-rotation-boscaljon-2011 --match yes` (or `--match no --note "..."`)
