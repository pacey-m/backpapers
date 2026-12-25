# Mean-Variance Optimal Currency Overlay for a Swiss Franc Investor (`optimal-currency-overlay-buesser-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: What Currency Hedge Ratio Is Optimal (Ralf Buesser, 2011). http://www.schweizerpersonalvorsorge.ch/fileadmin/user_uploads/Dateien/Downloads/studie_algofin.pdf
- Found by: openalex (`title:what currency hedge ratio is optimal`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's idea, choosing currency exposures by mean-variance optimisation jointly with the asset holdings, can be computed from daily ETF prices. It is tested as a long-short currency overlay from a Swiss franc viewpoint, with the unstated details filled in by standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns from the sampled closes (simple returns between consecutive sampled dates). Take rows at positions -1, -6, -11, ... of the price history and keep the latest 105. Use the same ddof=1 for S and c. Solve with np.linalg.solve; if S is singular, use np.linalg.lstsq. Apply the per-currency cap first, then compute the FXF weight, then the gross scaling. SPY, EWL, EZU, EWU, EWJ and IEF must always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review optimal-currency-overlay-buesser-2011 --match yes` (or `--match no --note "..."`)
