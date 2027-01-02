# Diversified FX Carry Across All Currency Pairs, Run at Constant Risk (`fx-carry-skew-lemperiere-2017`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Risk Premia: Asymmetric Tail Risks and Excess Returns (Y. Lempérière, C. Deremble, T. T. Nguyen, P. Seager, M. Potters, J. P. Bouchaud, 2017). https://arxiv.org/abs/1409.7720
- Found by: arxiv (`arxiv:1409.7720`); text used: full text (https://arxiv.org/html/1409.7720), read in memory, references and proofs removed (5,601 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a diversified FX carry portfolio (equal weight on every currency pair, ordered by interest-rate difference), and our daily currency and rate data can compute it. We copy it on the G10 half of the authors' 20 currencies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.85, annual return: None, annual vol: None
- Where: Section 5, text next to Table 5: fully diversified FX carry, equal weight on all ordered pairs of 20 developed-country currencies, January 1974 to January 2014 (skewness about -0.94). No trading costs are mentioned.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, second paragraph); our own choice: restriction to the ten G10 currencies
- Rule 2: found in the paper (Section 5, second paragraph)
- Rule 3: found in the paper (Section 5, end of second paragraph); our own choice: zero position for pairs with equal rates
- Rule 4: our own choice: netting the pair trades into nine dollar pairs
- Rule 5: found in the paper (Section 2.2, footnote 6); our own choice: 5% volatility target, absolute-return estimator, gross cap of 2

## Notes from extraction to coding
Check the sign convention of the engine's rate difference: it should be base-currency rate minus quote-currency rate. Flip it for USD_XXX pairs to get the currency's rate relative to USD. Rebuild the whole history of bare weights from past rate differences on each call (vectorised), so the volatility estimate does not depend on stored state. The bare return on day t uses the weights formed at t-1. Hold zero until at least 20 bare returns exist. If a currency has no price or rate on a date, leave it out of the ranking and keep the per-pair notional at 1/(number of available pairs). Apply the 2.0 gross cap to the sum of absolute weights of the nine dollar pairs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-skew-lemperiere-2017 --match yes` (or `--match no --note "..."`)
