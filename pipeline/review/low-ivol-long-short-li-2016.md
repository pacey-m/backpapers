# Low Minus High Idiosyncratic Volatility, Value-Weighted S&P 500 Quintiles (`low-ivol-long-short-li-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Low-Volatility Anomaly: Market Evidence on Systematic Risk vs. Mispricing (Xi Li, Rodney N. Sullivan, Luis García‐Feijóo, 2016). https://doi.org/10.2469/faj.v72.n1.6
- Found by: openalex (`doi:10.2469/faj.v72.n1.6`); text used: full text (https://ivey.uwo.ca/media/3v1lsjhb/the-low-volatility-anomaly-market-evidence-on-systemic-risk-vs-mispricing.pdf), read in memory, references and proofs removed (4,391 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms monthly quintiles on idiosyncratic volatility and reports the value-weighted return of buying the low-volatility stocks and shorting the high-volatility ones. The signal can be rebuilt from daily prices, with ETF stand-ins for the size and value factors, on S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data and Sample, p. 38); our own choice: S&P 500 members replace all listed stocks, and a market value is required for weighting.
- Rule 2: found in the paper (Data and Sample, p. 38); our own choice: ETF return spreads stand in for the Fama-French factors, and the T-bill rate is omitted.
- Rule 3: found in the paper (Data and Sample, p. 38)
- Rule 4: found in the paper (Tests and Results, rank portfolio test (Table 4), p. 41)
- Rule 5: found in the paper (Tests and Results, discussion of Table 4, p. 42)
- Rule 6: found in the paper (Tests and Results, discussion of Table 4, p. 42); our own choice: Market value is measured on the formation date.
- Rule 7: found in the paper (Data and Sample, p. 38)

## Notes from extraction to coding
Ask for enough history to cover the current calendar month plus the last close of the previous month, so the first return of the month can be computed. Take daily returns as close over previous close without forward-filling; a return is missing if either close is missing. Keep only sessions on which all seven ETFs have returns. Require at least 15 valid stock returns in the month. Rank only S&P 500 members, never the extra ETF columns. Exclude members with missing or non-positive market value. If two share classes of one company each carry the whole company's market value, count that value once by splitting it between them. Use ddof=1 for the residual standard deviation. Break ties by ticker so the result is deterministic, and make the five groups as equal in size as possible (for example with np.array_split). If fewer than 100 candidates exist, hold nothing. Return a full set of target weights each month so that names that left a group are closed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review low-ivol-long-short-li-2016 --match yes` (or `--match no --note "..."`)
