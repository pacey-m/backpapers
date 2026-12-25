# Markov-Switching Variance Regimes on Non-Equity Futures (`msregime-futures-managi-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Do socially responsible investment indexes outperform conventional indexes? (Shunsuke Managi, Tatsuyoshi Okimoto, Akimi Matsuda, 2012). https://doi.org/10.1080/09603107.2012.665593
- Found by: openalex (`doi:10.1080/09603107.2012.665593#markov-switching-regime-timing-on-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Markov-switching regime timing on futures: Apply the same weekly two-state Markov-switching rule (long in the low-variance regime, short in the high-variance regime) to non-equity futures: ZN=F, ZB=F, GC=F, HG=F, CL=F, ZC=F, ZS=F, 6E=F, 6J=F and 6A=F, equally weighted and rebalanced weekly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The two-state Markov-switching regime signal needs only weekly futures returns. Applied long-short to bond, metal, energy, grain and currency futures, it is distinct in instruments from an equity-index version.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Weekly closes: group daily closes by calendar week (for example resample on W-FRI, or group by ISO year and week) and take the last non-missing value. Drop empty weeks. The decision date is the last session of its week, so the current week is complete.
- Drop non-finite returns, and returns computed from a non-positive price, before taking the last 135.
- For numerical stability, the returns may be scaled by 100 before fitting. Apply the variance floor relative to the scaled sample variance.
- Filter with per-step normalisation. Compute state densities safely (floor the total likelihood at a tiny positive number).
- The initial state probabilities stay fixed at 0.5/0.5 during EM. The filter's first prediction uses them directly.
- The M-step uses smoothed probabilities for the means and variances, and smoothed joint probabilities for the transition matrix.
- The higher-variance state is identified after fitting, not by its index.
- If the sample variance is zero or the fit produces non-finite values, set that market's weight to 0.
- The model is deterministic: no random starts.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review msregime-futures-managi-2012 --match yes` (or `--match no --note "..."`)
