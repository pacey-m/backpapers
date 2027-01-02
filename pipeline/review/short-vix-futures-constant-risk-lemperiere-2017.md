# Short VIX Futures at Constant Risk (`short-vix-futures-constant-risk-lemperiere-2017`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Risk Premia: Asymmetric Tail Risks and Excess Returns (Y. Lempérière, C. Deremble, T. T. Nguyen, P. Seager, M. Potters, J. P. Bouchaud, 2017). https://arxiv.org/abs/1409.7720
- Found by: arxiv (`arxiv:1409.7720#short-vix-futures-at-constant-risk`); text used: full text (https://arxiv.org/html/1409.7720), read in memory, references and proofs removed (5,601 characters)
- One of several strategies in this paper: Short VIX futures at constant risk: Hold a short position in VIX futures, sized by the recent 20-day volatility of the position's own profit and loss and rebalanced daily. The paper reports it next to its short variance-swap strategy.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors test a short VIX futures position next to their short variance-swap strategy. It can be built with VIXY, an ETF that holds short-term VIX futures, and it differs in signal family and instrument from the three entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6, Risk Premia in option markets); our own choice: VIXY as the instrument holding VIX futures
- Rule 2: found in the paper (Section 2.2, footnote 6); our own choice: span convention, use of absolute returns with the sqrt(pi/2) and annualisation factors, 20-return minimum
- Rule 3: found in the paper (Section 2.2, footnote 6); our own choice: 10% volatility target and the weight limits
- Rule 4: found in the paper (Section 6, Risk Premia in option markets); our own choice: daily resizing

## Notes from extraction to coding
r = VIXY adjusted close pct_change(). m = r.abs().ewm(span=20, adjust=False, min_periods=20).mean(). vol = m * sqrt(pi/2) * sqrt(252). weight = -0.10 / vol, clipped to [-2, 0]. If vol is NaN or zero, the weight is 0. Return the target weight on every session (no 'no change' days). The warm-up is covered by the price history from 2015, so the backtest starts at the beginning of 2018. VIXY has had reverse splits, which the adjusted closes handle; use returns only, never price levels.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review short-vix-futures-constant-risk-lemperiere-2017 --match yes` (or `--match no --note "..."`)
