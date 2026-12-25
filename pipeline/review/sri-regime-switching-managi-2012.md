# Markov-Switching Bull/Bear Timing on SRI and Country Equity Indexes (`sri-regime-switching-managi-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Do socially responsible investment indexes outperform conventional indexes? (Shunsuke Managi, Tatsuyoshi Okimoto, Akimi Matsuda, 2012). https://doi.org/10.1080/09603107.2012.665593
- Found by: openalex (`doi:10.1080/09603107.2012.665593`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is mainly a performance comparison, but it identifies bull and bear regimes in SRI and conventional stock indexes with a Markov-switching model, which can be tested as a price-only regime-timing rule. The trading rule itself is our assumption, since only the abstract is available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly closes are the last available close of each calendar week (W-FRI grouping); the decision date is the last session of its week. Drop NaNs per ETF. Run the forward-backward recursions with per-step scaling to avoid underflow. In the M-step, update the initial state probabilities from the smoothed probabilities at the first observation, the transition matrix from the expected transition counts, and the means and variances as smoothed-probability-weighted moments, then apply the variance floor. Clip transition probabilities to [0.001, 0.999] and renormalise the rows. The bear state is chosen after fitting by comparing variances; the filtered probability is the forward-pass value at the last observation. Return full target weights on every weekly decision.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sri-regime-switching-managi-2012 --match yes` (or `--match no --note "..."`)
