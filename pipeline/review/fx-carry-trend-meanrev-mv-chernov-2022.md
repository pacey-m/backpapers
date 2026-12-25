# G10 Currency Portfolio on Carry, Trend and Mean-Reversion Signals (`fx-carry-trend-meanrev-mv-chernov-2022`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Pricing Currency Risks (Mikhail Chernov, Magnus Dahlquist, Lars A. Lochstoer, 2022). https://doi.org/10.1111/jofi.13190
- Found by: openalex (`doi:10.1111/jofi.13190`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jofi.13190)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract names three signals (interest differential, trend, mean reversion) used to build a mean-variance portfolio of G10 currencies. All three can be computed from the engine's daily G10 pair prices and interest differentials, so a simplified version is testable.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Read each pair's interest difference from the engine's rate-difference accessor. If the standard deviation of a signal across pairs is 0, set that standardised signal to 0. If all weights are 0, hold no position. Use log price returns of the pair as the engine provides them.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-trend-meanrev-mv-chernov-2022 --match yes` (or `--match no --note "..."`)
