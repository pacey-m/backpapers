# Realized minus Implied Volatility Spread (ETF long-short) (`volspread-bali-2009`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Volatility Spreads and Expected Stock Returns (Turan G. Bali, Armen Hovakimian, 2009). https://doi.org/10.1287/mnsc.1090.1063
- Found by: openalex (`doi:10.1287/mnsc.1090.1063`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's firm-level option signals are not available, but the realized-minus-implied volatility spread can be approximated for a few ETFs that have free CBOE implied volatility indices. This is a loose, low-confidence test of the idea; the call-put implied volatility spread cannot be built.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns on each ETF's own non-missing closes. Volatility index series may have gaps (especially ^GVZ and ^OVX): use the last non-NaN value only if it is within the last 5 rows of the price window. Break ties in the spread by the order of the ETF list, and make sure no ETF is in both legs. Return explicit zero weights for unselected ETFs and for all index tickers.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volspread-bali-2009 --match yes` (or `--match no --note "..."`)
