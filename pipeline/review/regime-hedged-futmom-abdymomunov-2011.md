# Futures Momentum Hedged with Volatility-Regime Equity Betas (`regime-hedged-futmom-abdymomunov-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Time variation of CAPM betas across market volatility regimes (Azamat Abdymomunov, James Morley, 2011). https://doi.org/10.1080/09603107.2011.577010
- Found by: openalex (`doi:10.1080/09603107.2011.577010#futures-momentum-with-regime-beta-hedge`); text used: abstract only (no open full text)
- One of several strategies in this paper: Futures momentum with regime-beta hedge: Cross-sectional 12-1 month momentum across non-equity futures (ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, 6E=F, 6J=F, 6A=F), long the top third and short the bottom third. The spread's equity beta is hedged with ES=F using volatility-regime betas, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The assigned variant (futures momentum hedged with volatility-regime equity betas) needs only daily futures settlement prices, and a two-state Markov-switching model can be estimated in numpy. It applies the paper's beta idea to non-equity futures, so it differs from an equity-portfolio main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Month-end closes are the last available close in each calendar month within the history; the current month is t. Forward-fill prices by at most 5 sessions before computing daily returns.
- Ties in the ranking: break them by the order of the instrument list (stable sort).
- Scale m and y by 100 inside the EM for numerical stability (the betas are unchanged).
- Variance floor: 1e-4 times the full-sample variance of the corresponding series (for w_s, of y).
- M-step: mu_s and v_s are gamma-weighted moments of m. a_s and b_s come from gamma-weighted least squares of y on [1, m], and w_s is the weighted mean squared residual. Transition probabilities come from the smoothed pairwise probabilities. The initial state probability is the smoothed probability of the first day.
- For the initial split, use only days where the 21-day standard deviation is defined, and assign the first 20 days to the low state. Initial parameters come from the M-step on these hard assignments.
- Compute densities in logs, or normalise at each filter step, to avoid underflow.
- No randomness. Instruments not selected, and ES=F when nothing is held, get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regime-hedged-futmom-abdymomunov-2011 --match yes` (or `--match no --note "..."`)
