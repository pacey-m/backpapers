# G10 Currency Value: Two-Year Reversal (`g10-fx-value-reversal-berge-2011`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Currency Carry Trades (Travis J. Berge, Òscar Jordà, Alan M. Taylor, 2011). https://doi.org/10.1086/658309
- Found by: openalex (`doi:10.1086/658309#g10-currency-value-reversal`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w16491)
- One of several strategies in this paper: G10 currency value reversal: At each month-end, rank the nine G10 pairs by their price change over about two years, buy the three that fell most and sell the three that rose most. It is a price-only stand-in for a real-exchange-rate value signal, recalled from the paper rather than taken from the supplied abstract.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The assigned value-reversal rule needs only daily G10 currency prices, which the engine has. It uses a long-horizon price reversal signal, which is different from a carry sort on interest rates.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes by grouping the daily closes by calendar month and keeping the last value. The current decision date is a month-end, so compare the last element with the one 24 positions earlier (at least 25 monthly values are needed). About 525 weekdays of history are required, within the 700-session window. Rank on the currency-in-USD change, after inverting the USD_XXX pairs, and only then flip the sign of the weights for those pairs. Break ties by the order of the instruments list. The interest-rate differences are not used in the signal; the engine applies rollover to the positions itself.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-fx-value-reversal-berge-2011 --match yes` (or `--match no --note "..."`)
