# Walk-Forward RSI and Bollinger Band Dip Buying on SPY (`rsi-bollinger-dip-spy-gundogan-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Surviving the Fee Wall: A Deflated-Sharpe, Overfitting-Aware Benchmark of Retail Algorithmic Trading Strategies for Sub-$5,000 Accounts (Dogukan Ali Gundogan, 2026). https://doi.org/10.5281/zenodo.21187189
- Found by: openalex (`doi:10.5281/zenodo.21187189#rsi-bollinger-mean-reversion-on-spy`); text used: full text (https://zenodo.org/records/21187190/files/topic-what-algorithmic-trading-strategies-are-2774ea.pdf), read in memory, references and proofs removed (3,465 characters)
- One of several strategies in this paper: RSI-Bollinger mean reversion on SPY: Short-horizon mean reversion on daily SPY bars using an RSI entry threshold and a Bollinger band, long or cash, with the RSI period, threshold, band window and width fitted walk-forward.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests an RSI-Bollinger mean-reversion family on SPY with stated parameter ranges and walk-forward fitting, which daily closes can reproduce, and its signal and instrument differ from the QQQ trend entry. It does not state the exit rule or how the two indicators combine, so the copy is graded low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.008, annual vol: None
- Where: Table 2, row 'Mean reversion SPY', out-of-sample net CAGR under the 10 bps retail preset, measured on the paper's synthetic data rather than real SPY prices. No Sharpe ratio is reported for this cell.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Problem Formulation, eq. (1)); our own choice: Full weight of 1.0 when long; next-close execution is the engine's.
- Rule 2: found in the paper (Section 4, Approach, strategy layer item (ii)); our own choice: Wilder's RSI, simple moving average and population standard deviation.
- Rule 3: found in the paper (Table 1 caption); our own choice: Fixed-seed random draws instead of TPE, seed 42, same candidates at every fit.
- Rule 4: found in the paper (Section 5, Experiments, Configuration); our own choice: Expanding-window reading, calendar two-month blocks.
- Rule 5: found in the paper (Section 3, eq. (3)); our own choice: 10 basis points total cost, 252-day annualisation, skipping candidates that never trade.
- Rule 6: found in the paper (Table 1, mean reversion rows); our own choice: Requiring RSI below the threshold and a close below the lower band, long only.
- Rule 7: our own choice: The whole exit rule, the absence of stops and the carry-over at re-fits.

## Notes from extraction to coding
Candidates: rng = np.random.default_rng(42); for each of 50, draw in this order n = rng.integers(2, 31), h = rng.uniform(10, 40), L = rng.integers(10, 51), k = rng.uniform(1.0, 3.0). Wilder RSI: ewm(alpha=1/n, adjust=False) of gains and of losses from the first available close; if average loss is 0 and average gain is positive, RSI = 100; if both are 0, RSI = 50. In the in-sample simulation the state s[d] starts flat and is forced flat for the first 49 sessions so all candidates have the same warm-up; s[d] = 1 if (s[d-1]=0 and entry at d) or (s[d-1]=1 and no exit at d), else 0. Net return on day d = s[d-2]*r[d] - 0.001*|s[d-2]-s[d-3]|, scored from the 52nd session to the end of the window. Ignore candidates with zero return variance; ties go to the first drawn; if none qualifies, take no new entries and close nothing early (with no parameters, stay in cash). The fit data must end at the last session before the current two-month block, so it can be cached by that date with no look-ahead. For the live decision, use the current holding to choose between the entry and exit test; return 'no change' when neither fires. The first decision starts flat and waits for a fresh entry signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-bollinger-dip-spy-gundogan-2026 --match yes` (or `--match no --note "..."`)
