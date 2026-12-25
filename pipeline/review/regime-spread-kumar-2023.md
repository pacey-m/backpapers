# High-Yield Credit Timing with a Gradual-Transition Regime Model (`regime-spread-kumar-2023`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Modeling Credit Spreads through Regime Switching with Gradual Transition (Pravesh Kumar, Rahul Sathyajit, Alexander Rudin, 2023). https://doi.org/10.3905/jfi.2023.1.164
- Found by: openalex (`doi:10.3905/jfi.2023.1.164`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is a two-state autoregressive hidden Markov model of high-yield spreads, and a spread proxy can be built from the daily prices of a high-yield ETF and a Treasury ETF. Only the abstract is available, so the trading rule and estimation details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Sample observations from the joint non-missing HYG/IEI closes (positions -1, -6, -11, ... of the trimmed 700-row window, then reversed). t is the observation index 0..T. In the M-step use the phi from the previous iteration for mu, the new mu for phi (with the previous sigma), and the new mu and phi for sigma. If a state's total gamma is below 1e-8, keep its previous mu and sigma. Compute emission densities in a numerically safe way, for example by flooring them at 1e-300. State labels do not matter for the forecast. Do not warm-start between dates, so the result stays deterministic and independent of call order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regime-spread-kumar-2023 --match yes` (or `--match no --note "..."`)
