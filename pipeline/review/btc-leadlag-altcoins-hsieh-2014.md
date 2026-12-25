# Bitcoin Leads the Altcoins: Weekly Lead-Lag (`btc-leadlag-altcoins-hsieh-2014`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The causal relationships between stock returns, trading volume, and volatility: Empirical evidence from Asian listed real estate companies (Hui-Ching Hsieh, 2014). https://doi.org/10.1108/ijmf-10-2013-0103
- Found by: openalex (`doi:10.1108/ijmf-10-2013-0103#bitcoin-lead-lag-in-altcoins`); text used: abstract only (no open full text)
- One of several strategies in this paper: Bitcoin lead-lag in altcoins: Apply the large-market-leads-smaller-markets rule to crypto: each week, go long an equal-weight basket of ETH-USD, LTC-USD, XRP-USD and BCH-USD if BTC-USD's past 7-day return is positive, and short it if negative. BTC-USD is used only as the signal.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only daily closes of BTC-USD and four large altcoins, all free from Yahoo. It applies the paper's large-market-leads-smaller-markets idea to a different asset class, so it is a loose proxy rather than a replication of the paper's test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The crypto calendar has every UTC day as a session, so the 7-day return is close[t] / close[t-7] - 1, using the last 8 rows. Do not forward-fill a missing BTC-USD value at either endpoint; return all-zero weights in that case. BCH-USD and most other coins start on Yahoo on 2017-11-09, which is enough history for a start in 2018. Always return target weights on each weekly date (never 'no change'), with BTC-USD set to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-leadlag-altcoins-hsieh-2014 --match yes` (or `--match no --note "..."`)
