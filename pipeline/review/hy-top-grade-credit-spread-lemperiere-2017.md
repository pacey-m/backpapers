# High-Yield Minus Top-Grade Corporate Bonds at Constant Risk (`hy-top-grade-credit-spread-lemperiere-2017`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Risk Premia: Asymmetric Tail Risks and Excess Returns (Y. Lempérière, C. Deremble, T. T. Nguyen, P. Seager, M. Potters, J. P. Bouchaud, 2017). https://arxiv.org/abs/1409.7720
- Found by: arxiv (`arxiv:1409.7720#high-yield-minus-top-grade-credit-spread`); text used: full text (https://arxiv.org/html/1409.7720), read in memory, references and proofs removed (5,601 characters)
- One of several strategies in this paper: High-yield minus top-grade credit spread: Long a high-yield (BB or CCC) US corporate bond index and short the AAA index in equal dollars, scaled by the strategy's own 20-day volatility and rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a long high-yield, short AAA US corporate bond portfolio run at constant risk. A high-yield ETF and a top-quality corporate bond ETF let us build it on the same market, and it is distinct from the FX carry and small-cap spread entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.45, annual return: None, annual vol: None
- Where: Figure 5 caption (left panel): risk-managed long high yield, short AAA, Sharpe 0.54/0.45 for CCC/BB. We take 0.45, reading the second figure as the BB/AAA version in the order the caption lists them; the CCC/AAA figure would be 0.54.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Risk Premia in the fixed-income world); our own choice: HYG as the high-yield leg and QLTA as the stand-in for the AAA index
- Rule 2: found in the paper (Section 4, Risk Premia in the fixed-income world)
- Rule 3: found in the paper (Section 2.2, footnote 6; Section 4); our own choice: Span of 20 as the smoothing constant of the exponential average
- Rule 4: found in the paper (Section 4, Risk Premia in the fixed-income world); our own choice: The 5% volatility target, the conversion from mean absolute return to volatility and the cap of 1 per leg
- Rule 5: found in the paper (Section 4, Risk Premia in the fixed-income world); our own choice: Execution at the next session's close

## Notes from extraction to coding
Compute returns with pct_change on the adjusted closes of both ETFs and drop rows where either is missing. Then take r = ret_HYG - ret_QLTA and m = r.abs().ewm(span=20, adjust=False, min_periods=20).mean().iloc[-1]. If m is NaN or not positive, return zero weights. The factor sqrt(pi/2) turns a mean absolute return into a standard deviation. Each call returns fresh target weights, with no state and no no-trade band.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hy-top-grade-credit-spread-lemperiere-2017 --match yes` (or `--match no --note "..."`)
