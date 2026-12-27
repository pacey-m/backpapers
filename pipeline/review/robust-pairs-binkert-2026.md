# Factor-Conditioned Robust Pairs Trading (`robust-pairs-binkert-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Stochastic Factors can Matter: Improving Robust Growth Under Ergodicity (Balint Binkert, David Itkin, Paul Mangers Bastian, Josef Teichmann, 2026). https://doi.org/10.1111/mafi.70072
- Found by: openalex (`doi:10.1111/mafi.70072`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/mafi.70072)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a mean-reversion pairs trade whose position depends on the spread and a stochastic factor, which can be approximated with daily ETF prices and the VIX. Only the abstract is available, so this is a loose test of the idea.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align each pair with the VIX by dropping dates where any of the three is missing, then take the last 252 rows. If the latest row is not today (a missing close today), give the pair zero weight. Use numpy least squares. Use ddof=0 for the residual standard deviation. No state is needed: weights depend only on the price window, and every session returns a full set of target weights, with ^VIX at 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review robust-pairs-binkert-2026 --match yes` (or `--match no --note "..."`)
