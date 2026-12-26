# Thermodynamic Stock-Bond Allocation with Stress and Uncertainty Temperatures (`thermo-alloc-nayar-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Thermodynamics of Asset Allocation (Revant Nayar, Ravindra Koneru, 2026). https://arxiv.org/abs/2612.41262
- Found by: arxiv (`arxiv:2612.41262`); text used: arXiv HTML (https://arxiv.org/html/2612.41262), references and proofs removed (1,121 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper gives a tradable dynamic stock-bond allocation whose core inputs are return moments from daily prices. Its two macro stress and uncertainty series are not available, but they can be loosely proxied with the VIX and Treasury-yield volatility.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align the four series on NYSE sessions and forward-fill missing ^VIX or ^TNX values. Drop rows before both SPY and BSV have returns. Compute skewness as m3 / m2^1.5 and excess kurtosis as m4 / m2^2 - 3, using population central moments in numpy. The 0.005 grid gives 201 candidates and can be vectorised as a matrix of portfolio returns. If the standard deviation of the rolling yield volatility is zero or fewer than 2 rolling values exist, set T_all = 0. Only changes in ^TNX are standardised, so its quoting scale does not matter. Trade daily to the new target weights with no no-trade band.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review thermo-alloc-nayar-2026 --match yes` (or `--match no --note "..."`)
