# Bitcoin and Litecoin Channel Breakout with a Fixed Holding Period (`channel-breakout-btc-ltc-hudson-2019`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Technical trading and cryptocurrencies (Robert S. Hudson, Andrew Urquhart, 2019). https://doi.org/10.1007/s10479-019-03357-1
- Found by: openalex (`doi:10.1007/s10479-019-03357-1#bitcoin-and-litecoin-channel-breakout`); text used: full text (https://link.springer.com/content/pdf/10.1007/s10479-019-03357-1.pdf), read in memory, references and proofs removed (10,843 characters)
- One of several strategies in this paper: Bitcoin and Litecoin channel breakout: The best in-sample rule for Bitcoin and Litecoin (CB2, 25-day channel, fixed holding period, long or short, daily). The paper prints four numbers for a rule with five parameters, one of them outside its own parameter grid, so the exact rule may not be recoverable.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper does state this strategy (the CB2 channel breakout, best in sample for both Bitcoin series and Litecoin), but Table 9 gives only four values for a rule with five parameters. Their order is not explained and 0.025 is in neither threshold grid, so the exact rule cannot be copied.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.0502, annual return: -0.001, annual vol: None
- Where: Table 9, p. 213: CoinDesk Bitcoin, rule CB2 25/0.05/0.025/5, out of sample over the first six months of 2018. The same table gives Sharpe -0.0641 for Bitstamp and 1.3553 (annual return 0.0775) for Litecoin.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review channel-breakout-btc-ltc-hudson-2019 --match yes` (or `--match no --note "..."`)
