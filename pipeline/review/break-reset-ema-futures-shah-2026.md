# Break-Reset 20/50 EMA Trend on Bond, Commodity and Currency Futures (`break-reset-ema-futures-shah-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Structural Break-Adjusted Moving Averages: Evaluating Exponential Trend-Following Rules Across Pre- and Post-Pandemic NIFTY 50 Regimes (Nirav Shah, 2026). https://doi.org/10.55041/ijcope.v2i12.073
- Found by: openalex (`doi:10.55041/ijcope.v2i12.073#break-reset-ema-trend-on-futures`); text used: full text (https://ijcope.org/wp-content/uploads/2026/12/tructural-Break-Adjusted-Moving-Averages-Evaluating-Exponential-Trend-Following-Rules-Across-Pre-and-Post-Pandemic-NIFTY-50-Regimes.pdf), read in memory, references and proofs removed (1,106 characters)
- One of several strategies in this paper: Break-reset EMA trend on futures: The same break-detection and restarted 20/50 EMA rule (long when the fast average is above the slow one, otherwise flat), applied daily and in equal weights to non-equity futures: ZN=F, ZB=F, GC=F, SI=F, HG=F, CL=F, NG=F, ZC=F, ZS=F, 6E=F, 6J=F and 6A=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The break detection and restarted 20/50 EMA signal need only daily prices, so they can be applied to the listed non-equity futures. Bonds, metals, energy, grains and currencies give returns distinct from the NIFTY 50 equity entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.991, annual return: 0.1245, annual vol: 0.1184
- Where: Table 3, p. 4, SB-Adjusted EMA (20/50), net of 10 bps, 2020 to November 2026. This is for the NIFTY 50 index with full-sample breakpoints, not for the futures portfolio tested here.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, p. 2); our own choice: 700-session trailing window, 252-close minimum, daily causal re-estimation
- Rule 2: found in the paper (Section 3.2, p. 2); our own choice: minimum segment length of 63 sessions
- Rule 3: found in the paper (Section 3.2, p. 2)
- Rule 4: found in the paper (Section 3.2, p. 2); our own choice: 0.0001 cut-off for keeping a break; truncation of the window at the data's ends
- Rule 5: found in the paper (Section 3.3, p. 3); our own choice: starting point when no break is kept; initial value equal to the restart day's close
- Rule 6: found in the paper (Section 3.3, p. 3)
- Rule 7: found in the paper (Section 3.3, p. 3); our own choice: equal 1/12 weights across the twelve markets

## Notes from extraction to coding
- Use the window of non-NaN closes for each market, up to the last 700. Require all prices to be positive before taking logs; drop any non-positive values.
- The strategy is called daily for 12 markets, so vectorise. Precompute segment SSRs for all (start, end) pairs from cumulative sums of t, t^2, y, y^2 and t*y. Centre y first for numerical stability, and clip tiny negative SSRs to 0. Then run the DP with numpy minimisation over the start index.
- The SSR matrix for x-terms depends only on segment length, so it can be computed once per n.
- Only K values that are feasible (n >= (K+1)*63) are considered. Compare BIC across K = 1..4 only; K = 0 is not a candidate, as in the paper. If SSR is 0, guard the log.
- BIC ties go to the smaller K.
- Chow test: the pooled regression and the two split regressions use the same observations [b-126, b+126), clipped to the window, where b is the index of the first session of the new segment. Neighbouring breaks do not truncate this window. If SSR_split is 0, treat the break as significant only if SSR_pooled > 0.
- The reset uses the latest break that passes the Chow test, even if a later selected break failed it.
- Return a full set of weights every day (0 or 1/12). No state is carried between calls.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review break-reset-ema-futures-shah-2026 --match yes` (or `--match no --note "..."`)
