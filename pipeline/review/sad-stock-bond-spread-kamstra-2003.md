# SAD Seasonal Stock-Bond Spread (Treasury vs S&P 500 Futures) (`sad-stock-bond-spread-kamstra-2003`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Winter Blues: A SAD Stock Market Cycle (Mark J. Kamstra, Lisa A. Kramer, Maurice David Levi, 2003). https://doi.org/10.1257/000282803321455322
- Found by: openalex (`doi:10.1257/000282803321455322#sad-stock-bond-seasonal-spread-futures`); text used: open-access PDF (https://www.econstor.eu/bitstream/10419/100871/1/wp2002-13.pdf), read in memory
- One of several strategies in this paper: SAD stock-bond seasonal spread (futures): Applies the autumn risk-aversion and winter recovery pattern across asset classes: from 21 September to 20 December long 10-year T-note futures (ZN=F) and short E-mini S&P 500 futures (ES=F), from 21 December to 20 March the reverse, and flat from 21 March to 20 September. Positions are set daily at the season changes.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The seasonal calendar needs only the date, and both legs are liquid futures. It is a long-short stock-bond spread, so its returns differ from simply timing the stock market, although the bond leg and the spread are our extension of the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the reference date from t's calendar date only, for example with np.busday_offset(t.date(), 2, roll='backward') and the default Mon-Fri week mask. Do not look up future sessions in the price data. Compare (month, day) tuples: autumn is (9,21) <= md <= (12,20); winter is md >= (12,21) or md <= (3,20); everything else is flat. No price history or warm-up is needed. In the flat season return zero weights for both instruments, not 'no change'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sad-stock-bond-spread-kamstra-2003 --match yes` (or `--match no --note "..."`)
