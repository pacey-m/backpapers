# VIX Entropy Regime Filter for US Equities (`entropy-vol-regime-schwill-2018`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Entropy Analysis of Financial Time Series (Stephan Schwill, 2018). https://arxiv.org/abs/1807.09423
- Found by: arxiv (`arxiv:1807.09423#entropy-based-volatility-regime-timing`); text used: arXiv HTML (https://arxiv.org/html/1807.09423), references and proofs removed (12,277 characters), cut to the first 200,000 of 240,104 characters
- One of several strategies in this paper: Entropy-based volatility regime timing: Compute approximate entropy (m=1, r=0.2 standard deviations, 60-day window) of the VIX, and hold US equity futures or SPY only while entropy is not unusually low against its own trailing history, since a sharp drop marks a volatility regime change. Out of the market in the low-entropy state (about a third of the time), checked daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Approximate entropy of the VIX needs only free daily closes, and the rule can trade SPY. The paper uses the measure to explain hedge fund beta changes rather than to trade, so the timing rule is our own derivation and a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute ApEn over the trailing VIX history inside the function: the last 311 valid closes give 252 rolling values. Vectorise the pairwise block distances with numpy (60x60 matrices), and optionally cache values by date. Self-matches guarantee C(i) > 0. If the window's standard deviation is 0, r = 0 and the formula still works with '<='. Use np.quantile(values, 1/3) with default linear interpolation. The first decision needs no special handling beyond the history requirement. SPY's target weight is 1.0 or 0.0, and ^VIX is always 0. Returning 'no change' when the state is the same as the current position is acceptable.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review entropy-vol-regime-schwill-2018 --match yes` (or `--match no --note "..."`)
