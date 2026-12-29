# Central-Tendency Reversion in G10 Currency Spreads (`ctou-fx-spreads-binkert-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Stochastic Factors can Matter: Improving Robust Growth Under Ergodicity (Balint Binkert, David Itkin, Paul Mangers Bastian, Josef Teichmann, 2026). https://doi.org/10.1111/mafi.70072
- Found by: openalex (`doi:10.1111/mafi.70072#central-tendency-reversion-in-g10-currency-spreads`); text used: full text (https://arxiv.org/html/2512.24906), read in memory, references and proofs removed (38,514 characters)
- One of several strategies in this paper: Central-tendency reversion in G10 currency spreads: Apply the same rule (position proportional to minus the gap between a hedged spread and its exponentially weighted central level, divided by spread variance) daily to currency-pair spreads such as AUD_USD vs NZD_USD, EUR_USD vs GBP_USD, USD_NOK vs USD_SEK and EUR_USD vs USD_CHF.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's pairs-trading section gives a closed-form position for the Central Tendency Ornstein-Uhlenbeck spread model, which needs only the two legs' daily prices and so can be applied unchanged to G10 currency-pair spreads. The paper leaves estimation on real data open, so those steps are our choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7.3.1); our own choice: The four currency-pair spreads
- Rule 2: found in the paper (Section 7.3.1); our own choice: OLS with intercept, 500-session window, price normalisation
- Rule 3: found in the paper (Section 7.3.2); our own choice: 60-session half-life and initialisation
- Rule 4: found in the paper (Section 7.3.2); our own choice: Estimation of reversion speed and variance by rolling least squares
- Rule 5: found in the paper (Section 7.3.2); our own choice: Flat when the estimated reversion speed is not positive
- Rule 6: our own choice: Equal capital per spread and the gross cap of 2
- Rule 7: our own choice: Daily rebalancing with no threshold or stop

## Notes from extraction to coding
Require 500 non-missing common sessions for both legs; otherwise that spread has zero weight. The EWMA uses alpha = 1 - 0.5**(1/60) with adjust=False. The regression for k uses the 499 differences in the window: x = -(X[:-1] - Y[:-1]), dy = X[1:] - X[:-1], k = sum(x*dy)/sum(x*x), v = mean((dy - k*x)**2). Guard against a zero denominator. Apply the 0.25 factor before netting and the gross cap after netting. Always return the full weight vector; never return 'no change'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ctou-fx-spreads-binkert-2026 --match yes` (or `--match no --note "..."`)
