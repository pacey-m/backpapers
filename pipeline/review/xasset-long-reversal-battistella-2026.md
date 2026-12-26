# Cross-Asset Long-Horizon Reversal (`xasset-long-reversal-battistella-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Inside Schrödinger’s Box: The Multiverse of Multi-Asset Backtesting (Arnaud Battistella, Jean-Charles Bertrand, Guillaume Coqueret, Nicholas McLoughlin, 2026). https://doi.org/10.3905/jpm.2026.106
- Found by: openalex (`doi:10.3905/jpm.2026.106#cross-asset-long-horizon-reversal`); text used: abstract only (no open full text)
- One of several strategies in this paper: Cross-asset long-horizon reversal: Monthly long-short overlay on the nine asset-class ETFs that buys the three with the weakest return over roughly the past two years (skipping the last year where history allows) and shorts the three strongest. This is our assumed value-type signal family.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A long-horizon (value-type) reversal signal across asset classes needs only daily adjusted closes of liquid ETFs. Only the abstract is available, so the asset list, signal definition and portfolio construction are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last available close of each calendar month in the history passed in; the current decision date is month t. Index by position in that monthly series: t-12 is iloc[-13], t-32 is iloc[-33]. If the series has fewer than 33 rows, use the first row, provided there are at least 25 rows. The first month in the history window may be partial, which is fine because its last close is still a true month-end. Apply the fallback per ETF using its first non-missing month-end. Break ranking ties by the order of the instrument list (stable sort). Make sure the sum of absolute weights does not exceed 2 through floating-point rounding.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review xasset-long-reversal-battistella-2026 --match yes` (or `--match no --note "..."`)
