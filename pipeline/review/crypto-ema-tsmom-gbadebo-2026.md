# Crypto Time-Series Momentum from Normalised EMA Crossovers (`crypto-ema-tsmom-gbadebo-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Momentum Trading in Cryptocurrencies: A Comparative Study of Time-Series and Cross-Sectional Strategies (Adedeji Daniel Gbadebo, 2026). https://doi.org/10.15388/batp.2026.1
- Found by: openalex (`doi:10.15388/batp.2026.1`); text used: full text (https://www.zurnalai.vu.lt/BATP/article/download/44540/42590), read in memory, references and proofs removed (3,473 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and back-tests a daily time-series momentum rule on eight coins, and its signal needs only daily closes that Yahoo provides. It leaves the tanh sensitivity and some smoothing lengths open and contradicts itself on position sizing, so the copy is graded low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.3196, annual vol: None
- Where: Table 3, Time-Series Momentum column (gross of costs, 2020-2025 sample after warm-up). The table's Sharpe ratio (0.028174) and volatility (0.026301) are daily figures; no annualised values are given.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1 Data); our own choice: Giving a coin zero weight while a longer gap lasts.
- Rule 2: found in the paper (Section 2.2.2); our own choice: Starting each average at the coin's first available close.
- Rule 3: found in the paper (Section 2.2.3, equation 7)
- Rule 4: found in the paper (Section 4 Back-test (warm-up), with equation 8); our own choice: Sample standard deviation.
- Rule 5: found in the paper (Section 4 Back-test (warm-up), with equation 9); our own choice: Smoothing lengths of 24 and 48 for the two shorter pairs (long length of each pair).
- Rule 6: found in the paper (Section 2.3.1 Signal generation, equations 10-11); our own choice: alpha = 1.
- Rule 7: found in the paper (Section 2.3.1, equation 12); our own choice: Handling of a zero standard deviation.
- Rule 8: found in the paper (Section 4 Back-test and Section 3.1, equation 13); our own choice: Clipping S to the range -1 to +1.
- Rule 9: found in the paper (Section 4 Back-test)

## Notes from extraction to coding
Use pandas ewm(alpha=1-exp(-1/L), adjust=False).mean() on each coin's own series from its first valid close; do not let leading NaNs of younger coins affect older ones. Apply the forward fill with a limit of 2 days. The 30-day rolling std needs a full 30 observations. The second EMA starts at the first valid y_k. If the x_k std is zero, treat y_k as 0. tanh can saturate to exactly 1, so u may be constant over 30 days: treat a near-zero std of u (for example below 1e-12) as zero and use sign(u). Count the 223 closes per coin; before all eight qualify, return all-zero weights. Returns are the engine's; the signal uses price levels, not log prices. The request history needed is all available (expanding window), since the EMAs are recursive.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-ema-tsmom-gbadebo-2026 --match yes` (or `--match no --note "..."`)
