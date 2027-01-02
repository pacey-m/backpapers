# Ether-Litecoin Cointegration Pairs Trading (`ethltc-pairs-park-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Statistical Arbitrage Strategies Using Cointegration Analysis in Cryptocurrency Markets (Taekyung Park, 2026). https://doi.org/10.30574/ijsra.2026.18.2.0283
- Found by: openalex (`doi:10.30574/ijsra.2026.18.2.0283#eth-ltc-cointegration-pairs`); text used: full text (https://ijsra.net/sites/default/files/fulltext_pdf/IJSRA-2026-0283.pdf), read in memory, references and proofs removed (2,923 characters)
- One of several strategies in this paper: ETH-LTC cointegration pairs: The same 60-day spread z-score rule (enter beyond 2, exit at 0, stop beyond 3, equal dollar legs) applied to Ether against Litecoin, checked daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and reports an Ether-Litecoin pairs trade that daily crypto closes can reproduce. It uses a different spread from the Bitcoin-Ether entry, and it is graded low because the paper does not say how the hedge coefficient is estimated for trading.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.58, annual return: 0.1312, annual vol: 0.1023
- Where: Table 6, p. 523, ETH-LTC column, full sample January 2022 to October 2024; Table 8 shows the same figures at 0.05% cost per trade. The stated 4.5% risk-free rate, return and volatility do not appear to reproduce the Sharpe ratio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract)
- Rule 2: found in the paper (Section 3.5.1, p. 519); our own choice: The 1,035-day trailing window and daily re-estimation
- Rule 3: found in the paper (Section 3.6, step 1, p. 519)
- Rule 4: found in the paper (Section 3.6, step 2, p. 520); our own choice: Sample standard deviation and including the current day
- Rule 5: found in the paper (Section 3.6, step 3, p. 520); our own choice: No entry when z is already beyond -3
- Rule 6: found in the paper (Section 3.6, step 3, p. 520); our own choice: No entry when z is already beyond +3
- Rule 7: found in the paper (Section 3.6, step 3, p. 520)
- Rule 8: found in the paper (Section 3.6, step 3, p. 520); our own choice: Re-entry after a stop
- Rule 9: found in the paper (Section 3.6, step 4, p. 520); our own choice: Applying the 20% limit to each leg
- Rule 10: our own choice: No rebalancing during a trade and same-day reversal

## Notes from extraction to coding
The universe is ETH-USD and LTC-USD. Drop days where either close is missing before taking the 1,035-observation window. The 60 spread values all use the beta estimated on day t; do not splice together betas from earlier days. Apply no cointegration test or filter on beta's sign or size: the legs are always equal in dollars, whatever beta is. Read the trade direction from the currently held position (sign of the ETH weight). On each day, first check exits for an open position (zero crossing, or |z| > 3), then, if flat, check entries with 2 < |z| <= 3. Return 'no change' when no entry or exit occurs. If the 60-day standard deviation is zero or not finite, make no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ethltc-pairs-park-2026 --match yes` (or `--match no --note "..."`)
