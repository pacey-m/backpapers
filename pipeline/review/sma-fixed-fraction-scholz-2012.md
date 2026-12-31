# Long-or-Cash SMA Timing with a 25% Fixed Fraction on Global Equity Markets (`sma-fixed-fraction-scholz-2012`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Size matters! How position sizing determines risk and return of technical timing strategies (Peter Scholz, 2012). https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf
- Found by: openalex (`title:size matters how position sizing determines risk and return of technical timing strategies`); text used: full text (https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf), read in memory, references and proofs removed (6,800 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's trading system (a long-or-cash moving-average rule with a constant fraction of capital per trade) needs only daily prices. Its equity index markets can be proxied with country ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.2075, annual return: 0.0101, annual vol: 0.0489
- Where: Table 4, p. 29: f-25%, SMA(5), middle drift row (0.086), volatility 26%. The same figures appear in Table 10. These come from 10,000 simulated random-walk paths over 10 years, not from real market data.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III.1, p. 5); our own choice: ETF proxies and the equal 1/32 split across markets
- Rule 2: found in the paper (Section III.2, p. 5); our own choice: choice of the 5-day window among the seven tested
- Rule 3: found in the paper (Section III.2, p. 5)
- Rule 4: found in the paper (Section III.2, p. 5)
- Rule 5: found in the paper (Section III.3, p. 6); our own choice: choice of 25% among the tested fractions; division by 32 markets
- Rule 6: found in the paper (Section III.3, p. 6); our own choice: drifted-weight formula relative to the market's budget
- Rule 7: found in the paper (Section III.3, p. 6)

## Notes from extraction to coding
Compute SMA5 from the 5 closes strictly before the decision date; the condition is close >= SMA for long. On the first decision, open every market in the long state at 0.25/32. For held positions use g = current close / the position's entry price as supplied by the engine. For a position ordered but with no entry price yet, use g = 1. On any session where at least one market changes state, return the full weight vector, with held markets at the drifted formula weight. If an ETF has no close or fewer than 5 prior closes, give it weight 0. The budget stays 1/32 regardless of how many markets are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sma-fixed-fraction-scholz-2012 --match yes` (or `--match no --note "..."`)
