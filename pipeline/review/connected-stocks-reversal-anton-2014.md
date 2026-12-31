# Connected Stocks: Reversal Confirmed by Commonly Owned Stocks (`connected-stocks-reversal-anton-2014`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Connected Stocks (Miguel Angel Anton, Christopher Polk, 2014). https://doi.org/10.1111/jofi.12149
- Found by: openalex (`doi:10.1111/jofi.12149`); text used: full text (https://researchonline.lse.ac.uk/id/eprint/43098/1/Connected%20Stocks%28published%29.pdf), read in memory, references and proofs removed (7,629 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal needs stock-by-stock holdings of active US mutual funds to say which stocks are connected, and price data cannot supply that. The earlier one-line description was also wrong: the connected return confirms the stock's own return (buy when both are low, sell when both are high), and no gap between the two is traded.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: No Sharpe ratio is given in the supplied text. Table 10 and Section 3.4 report only factor alphas for this strategy (five-factor alpha of 57 bp a month, t = 2.95), which are not total returns.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review connected-stocks-reversal-anton-2014 --match yes` (or `--match no --note "..."`)
