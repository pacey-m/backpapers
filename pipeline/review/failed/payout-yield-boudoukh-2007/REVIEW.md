# High Payout Yield Minus Market (Buyback and Shareholder-Yield ETFs) (`payout-yield-boudoukh-2007`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: On the Importance of Measuring Payout Yield: Implications for Empirical Asset Pricing (Jacob Boudoukh, Roni Michaely, Matthew P. Richardson, Michael R. Roberts, 2007). https://doi.org/10.1111/j.1540-6261.2007.01226.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2007.01226.x`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/j.1540-6261.2007.01226.x)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's high-minus-low (net) payout yield factor needs dividend, buyback and issuance data, but US-listed buyback and shareholder-yield ETFs trade a close version of the sort. Holding them against the market gives a loose but testable long-short proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return the fixed weights {PKW: 0.5, SYLD: 0.5, SPY: -1.0} on every month-end once all three have a valid price on the decision date; otherwise return all zeros. No lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review payout-yield-boudoukh-2007 --match yes` (or `--match no --note "..."`)
