# Long-Short Minimum-Variance Portfolio of Multi-Asset ETFs (`ls-minvar-balanced-etfs-afroz-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Revisiting Equity-Bond Diversification under Tail Risk and Structural Market Change: Evidence from Global ETFs and Model-Implied Option Prices (Farzana Afroz, Abootaleb Shirvani, Nicholas Appiah, Svetlozar T. Rachev, Frank J. Fabozzi, 2026). https://arxiv.org/abs/2611.21897
- Found by: arxiv (`arxiv:2611.21897`); text used: arXiv HTML (https://arxiv.org/html/2611.21897), references and proofs removed (6,403 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's rolling-window long-short minimum-variance portfolio of multi-asset ETFs needs only daily adjusted closes. It is a risk-weighting scheme without a return signal, so the hedged long-short version is used, limited to the US-listed funds with long enough histories.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Solve the quadratic programme with numpy only and deterministically. One option is ADMM, or accelerated projected gradient with a fixed starting point of equal weights and a fixed step of 1/(2*largest eigenvalue of S). The feasible set is {sum w = 1, -0.3 <= w_i <= 1.3, sum of negative parts <= 0.5}; with sum w = 1 this is the same as sum |w| <= 2. A Euclidean projection onto it can be done by nested bisection on the two multipliers (the budget constraint, and the short cap when it binds). Alternatively, write w = p - n with p in [0, 1.3], n in [0, 0.3] and sum n <= 0.5. The ETFs are highly correlated, so S is ill-conditioned: use enough iterations or a tight tolerance. Multiplying S by a constant (for example dividing by its mean diagonal) does not change the solution and helps numerics. After solving, make sure sum |w| does not exceed 2 by floating-point error.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ls-minvar-balanced-etfs-afroz-2026 --match yes` (or `--match no --note "..."`)
