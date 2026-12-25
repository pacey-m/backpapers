# Momentum Hedged with Volatility-Regime CAPM Betas (`regime-beta-momentum-abdymomunov-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Time variation of CAPM betas across market volatility regimes (Azamat Abdymomunov, James Morley, 2011). https://doi.org/10.1080/09603107.2011.577010
- Found by: openalex (`doi:10.1080/09603107.2011.577010`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper studies how momentum and book-to-market portfolio betas change between calm and volatile market regimes, and finds that returns often remain unexplained by the CAPM. This gives a testable trade: a momentum winners-minus-losers portfolio hedged with a regime-dependent market beta, computable from daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
EM initialisation (deterministic): both means = sample mean; variances = 0.5 and 3 times the sample variance; transition matrix with stay probability 0.98 in each state; initial state probabilities 0.5/0.5. Run at most 200 iterations, stopping when the log-likelihood improves by less than 1e-6. Floor each variance at 0.05 times the sample variance, and clip stay probabilities to [0.5, 0.999]. Use a scaled forward-backward recursion to avoid underflow. Assign the high/low labels after fitting.

SPY is the hedge and market series only. Exclude it from the momentum ranking and from the member set.

Month-end prices are the last close of each calendar month in the history. The 12-months-earlier price is the 13th-from-last month-end, counting the current one, and the 1-month-earlier price is the 2nd-from-last. Do not forward-fill missing prices when computing daily returns.

The filtered probability vector p (state at T) is propagated as p_h = p_(h-1) times P, with P row-stochastic, for h = 1..21.

Drop days with no spread return from the regressions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regime-beta-momentum-abdymomunov-2011 --match yes` (or `--match no --note "..."`)
