# Currency Carry Trade: High-Minus-Low Interest Rate Baskets (G10) (`carry-tail-ames-2014`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Upside and Downside Risk Exposures of Currency Carry Trades via Tail Dependence (Matthew Ames, Gareth W. Peters, Guillaume Bagnarosa, Ioannis Kosmidis, 2014). https://arxiv.org/abs/1406.4322
- Found by: arxiv (`arxiv:1406.4322`); text used: full text (https://arxiv.org/html/1406.4322), read in memory, references and proofs removed (3,876 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors form a long high-interest, short low-interest currency basket portfolio and show its cumulative returns, and the interest-differential signal is available for currency pairs. The copula tail-dependence work only analyses that portfolio's risk and is not a trading signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, data description); our own choice: Restricting the universe to the nine non-dollar G10 currencies.
- Rule 2: found in the paper (Section 5, portfolio construction); our own choice: Using interest-rate differences in place of the forward-to-spot ratio.
- Rule 3: found in the paper (Section 5, portfolio construction); our own choice: Rounding one fifth of nine currencies to 2.
- Rule 4: found in the paper (Section 5, portfolio construction); our own choice: Rounding one fifth of nine currencies to 2.
- Rule 5: found in the paper (Section 5, last paragraph); our own choice: Equal weights within each basket and 100% of NAV per leg.
- Rule 6: found in the paper (Section 1, introduction); our own choice: Resetting the weights to target every session.

## Notes from extraction to coding
Rate-difference sign: assume the engine's pair difference is base-currency rate minus quote-currency rate (check the engine's convention). The foreign-minus-USD value is that number for XXX_USD and its negative for USD_XXX. No lookback is needed, so trade from the first decision date. If a pair has no price or rate on a date, leave it out of the ranking; if fewer than 4 currencies are available, hold no positions. Break ties in the rate difference deterministically by currency code in alphabetical order. Return the full target weights on every session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-tail-ames-2014 --match yes` (or `--match no --note "..."`)
