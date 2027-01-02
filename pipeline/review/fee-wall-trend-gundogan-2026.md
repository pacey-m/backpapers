# Walk-Forward Moving-Average Trend with Volatility Targeting on QQQ (`fee-wall-trend-gundogan-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Surviving the Fee Wall: A Deflated-Sharpe, Overfitting-Aware Benchmark of Retail Algorithmic Trading Strategies for Sub-$5,000 Accounts (Dogukan Ali Gundogan, 2026). https://doi.org/10.5281/zenodo.21187189
- Found by: openalex (`doi:10.5281/zenodo.21187189`); text used: full text (https://zenodo.org/records/21187190/files/topic-what-algorithmic-trading-strategies-are-2774ea.pdf), read in memory, references and proofs removed (3,465 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a daily trend-following rule on QQQ that can be computed from free daily closes, although its own results come from synthetic data. The copy is loose because the exact signal formula is not given and the Optuna parameter search has to be replaced.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.247, annual vol: None
- Where: Table 2, row Trend-following QQQ: out-of-sample net CAGR under the 10 bps retail preset, on seeded synthetic data rather than real QQQ prices. No Sharpe ratio is reported for it (the Section 6 text gives Sortino 2.00 and Calmar 1.34).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract); our own choice: Trading QQQ alone rather than an undefined ETF rotation.
- Rule 2: found in the paper (Section 4, strategy layer); our own choice: EMA rather than SMA, and how the entry band is applied.
- Rule 3: found in the paper (Section 3, after equation (1)); our own choice: The 20-session realised volatility window and the exact sizing formula.
- Rule 4: found in the paper (Table 1, trend-following rows)
- Rule 5: found in the paper (Section 5, Configuration); our own choice: Anchoring at the start of our data (2015) and the calendar alignment of the two-month blocks.
- Rule 6: found in the paper (Section 3, objective)
- Rule 7: found in the paper (Section 3, after equation (6)); our own choice: Seeded random search instead of the TPE sampler.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules fit each block on a rolling six-month window. The paper specifies anchored walk-forward (Introduction, Problem Formulation, Configuration). The in-sample start should stay fixed at the first data date and expand each fold, with six months as the initial length, then two-month out-of-sample blocks. (the paper: "sample / 2-month out-of-sample anchored windows")

## Notes from extraction to coding
The function must use all history so far (expanding window). Parameters for a block depend only on the block and on closes before its first session, so every call within a block gets the same set; cache them per block. Seed numpy.random.RandomState with, for example, 42 + year*6 + block index (0-5). Draw integer spans as round(exp(uniform(log lo, log hi))). Draw fast first, then slow from [max(20, 2*fast+1), 200] so that slow > 2*fast. EMA: pandas ewm(span=n, adjust=False).mean() over all closes from the start of the data. In the fit, weights follow the same signal-and-size formula as live, with weight 0 until 20 daily returns exist. Use all returns dated from the first data date to the last session before the block. Turnover cost is 0.001 x |change in weight|. A candidate with zero return variance (never invested) scores minus infinity. Ties go to the first drawn. If every candidate is never invested, hold cash for the block. Annualise with 252. Return the target weight on every date (0 when the signal is off).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fee-wall-trend-gundogan-2026 --match yes` (or `--match no --note "..."`)
