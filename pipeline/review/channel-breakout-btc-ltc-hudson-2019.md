# Bitcoin and Litecoin 25-Day Narrow-Channel Breakout, Five-Day Long or Short (`channel-breakout-btc-ltc-hudson-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Technical trading and cryptocurrencies (Robert S. Hudson, Andrew Urquhart, 2019). https://doi.org/10.1007/s10479-019-03357-1
- Found by: openalex (`doi:10.1007/s10479-019-03357-1#bitcoin-and-litecoin-channel-breakout`); text used: full text (https://link.springer.com/content/pdf/10.1007/s10479-019-03357-1.pdf), read in memory, references and proofs removed (10,843 characters)
- One of several strategies in this paper: Bitcoin and Litecoin channel breakout: The best in-sample rule for Bitcoin and Litecoin (CB2, 25-day channel, fixed holding period, long or short, daily). The paper prints four numbers for a rule with five parameters, one of them outside its own parameter grid, so the exact rule may not be recoverable.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the CB2 channel breakout in its appendix and reports it as the best in-sample rule for Bitcoin and Litecoin (Table 9), and it needs only daily closes. The printed parameter string is incomplete and partly off the stated grid, so this is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.0502, annual return: -0.001, annual vol: None
- Where: Table 9, p. 213, CoinDesk Bitcoin row, rule CB2 25/0.05/0.025/5, out of sample over the first six months of 2018. This is the Bitcoin half only; the same table gives the Litecoin rule an annualised Sharpe of 1.3553 and return of 0.0775. No combined figure is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 9 caption, p. 213); our own choice: Equal 50% split between the two coins.
- Rule 2: found in the paper (Appendix, Channel Breakout Trading Rules, p. 217); our own choice: c = 0.05 read from the parameter string; channel measured on the closes before the confirmation window.
- Rule 3: found in the paper (Appendix, Channel Breakout Trading Rules, pp. 217-218)
- Rule 4: found in the paper (Appendix, CB1 and CB2 definitions, p. 218); our own choice: x = 0.025 as the reading of the parameter string; d = 2, which is not printed for this rule.
- Rule 5: found in the paper (Appendix, CB2 definition, p. 218); our own choice: k = 5 read as the last printed number; signals during the holding period are ignored.
- Rule 6: found in the paper (Section 4, p. 197); our own choice: Half of NAV per coin.

## Notes from extraction to coding
For each coin, rebuild the position by walking forward through all closes available up to the decision date, so the result is deterministic and needs no stored state. At least 27 valid closes are needed (25 for the channel plus 2 for confirmation); skip missing values. At day i the channel uses closes[i-26:i-1] (25 values, ending at i-2), and both closes[i-1] and closes[i] are compared with the same bounds. A signal at day i while flat sets the position for decision days i to i+4; at day i+5 it is flat unless a new signal fires that day, which may then be taken. Return 'no change' on days when neither coin's position changes, to avoid daily rebalancing trades. Trades will be very few; do not loosen the thresholds to create more.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review channel-breakout-btc-ltc-hudson-2019 --match yes` (or `--match no --note "..."`)
