# Currency Carry Trade: High Minus Low Interest Rate Baskets (`carry-baskets-ames-2013`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Reinvestigating the Uncovered Interest Rate Parity Puzzle via Analysis of Multivariate Tail Dependence in Currency Carry Trades (Matthew Ames, Guillaume Bagnarosa, Gareth W. Peters, 2013). https://arxiv.org/abs/1303.4314
- Found by: arxiv (`arxiv:1303.4314`); text used: full text (https://arxiv.org/html/1303.4314), read in memory, references and proofs removed (7,817 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors form a monthly carry portfolio, long the highest-rate fifth of currencies and short the lowest, and plot its cumulative returns; the signal is available from our currency rate data. The copula tail-dependence analysis only measures risk and does not change positions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3); our own choice: Restricting the currencies to the G10 (data limit).
- Rule 2: found in the paper (Section 3)
- Rule 3: found in the paper (Section 3.1); our own choice: Using the interest-rate difference in place of the forward to spot ratio.
- Rule 4: found in the paper (Section 3.1); our own choice: Rounding of n/5 and tie-breaking.
- Rule 5: found in the paper (Section 4); our own choice: Equal weights and 100% of NAV for the leg.
- Rule 6: found in the paper (Section 3.1); our own choice: Equal weights and 100% of NAV for the leg.
- Rule 7: found in the paper (Section 3)

## Notes from extraction to coding
Map each currency to its pair with sign +1 for XXX_USD (EUR, GBP, AUD, NZD) and -1 for USD_XXX (JPY, CHF, CAD, NOK, SEK). The foreign-minus-US difference is sign times the pair's rate difference, assuming the engine defines that difference as base minus quote; check this. Pair weight = sign times currency weight. Use only currencies with a price and a rate difference on the decision date. k = max(1, floor(n/5 + 0.5)); if n < 2, hold nothing. The first decision is the first month-end available, and no lookback is needed. For the human checker: a later journal version by the same authors under a different title may exist (not verified); the backtest starts in 2018 either way.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-baskets-ames-2013 --match yes` (or `--match no --note "..."`)
