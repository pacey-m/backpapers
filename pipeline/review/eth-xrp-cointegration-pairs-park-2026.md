# Ether-XRP Cointegration Pairs Trading (`eth-xrp-cointegration-pairs-park-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Statistical Arbitrage Strategies Using Cointegration Analysis in Cryptocurrency Markets (Taekyung Park, 2026). https://doi.org/10.30574/ijsra.2026.18.2.0283
- Found by: openalex (`doi:10.30574/ijsra.2026.18.2.0283#eth-xrp-cointegration-pairs`); text used: full text (https://ijsra.net/sites/default/files/fulltext_pdf/IJSRA-2026-0283.pdf), read in memory, references and proofs removed (2,923 characters)
- One of several strategies in this paper: ETH-XRP cointegration pairs: The same daily spread z-score rule applied to Ether against XRP, a pair the paper rates only weakly cointegrated but still trades and reports.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper applies its 60-day z-score pairs rule to Ether against XRP and reports the result, and both coins have free daily prices. The pair differs from the two already in the library by trading XRP.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.56, annual return: 0.0654, annual vol: 0.1489
- Where: Table 6, ETH-XRP column, pp. 523-524: full sample January 2022 to October 2024, with a 4.5% risk-free rate. The cost assumption for this pair is not stated. The reported Sharpe ratio does not appear consistent with the reported return, volatility and risk-free rate.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, p. 518)
- Rule 2: found in the paper (Section 2.2, p. 517); our own choice: 365-day trailing window and daily re-estimation
- Rule 3: found in the paper (Section 3.6, p. 519); our own choice: applying today's beta to all 60 days
- Rule 4: found in the paper (Section 3.6, p. 520); our own choice: sample standard deviation, with today included
- Rule 5: found in the paper (Section 3.6, p. 520); our own choice: no entry when |z| is above 3
- Rule 6: found in the paper (Section 3.6, p. 520); our own choice: reversing on the same close
- Rule 7: found in the paper (Section 3.6, p. 520); our own choice: re-entry without a waiting period
- Rule 8: found in the paper (Section 3.6, p. 520); our own choice: 20% applies to the whole pair (10% per leg); no rebalancing while open

## Notes from extraction to coding
Align the two series on common dates and use only data up to the decision date. Require 365 non-missing joint closes; the first decision comes about November 2018. The intercept of the regression does not enter the z-score, because the 60-day mean is subtracted. Beta may be small or negative in some windows; keep the same rule and equal dollar legs (long ETH and short XRP for a long spread) regardless. Read the current position's direction from the sign of the ETH holding. Return 'no change' when a position is open and no exit triggers, and also when flat with no entry. Check exits (mean crossing and stop) first, then entries. The stop applies only on the adverse side; a jump past zero to the other side is a mean exit, followed by a reversal only if 2 < |z| <= 3. If the spread's standard deviation is zero or not finite, make no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review eth-xrp-cointegration-pairs-park-2026 --match yes` (or `--match no --note "..."`)
