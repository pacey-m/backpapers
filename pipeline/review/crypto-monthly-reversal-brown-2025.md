# Crypto One-Month Cross-Sectional Reversal (`crypto-monthly-reversal-brown-2025`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Winners Revert, Losers Revert—Granularity Matters (Rob Brown, Bo Wang, 2025). https://doi.org/10.3905/jbis.2025.1.102
- Found by: openalex (`doi:10.3905/jbis.2025.1.102#crypto-cross-sectional-one-month-reversal`); text used: abstract only (no open full text)
- One of several strategies in this paper: Crypto cross-sectional one-month reversal: At each month-end, buy the third of large crypto pairs (BTC-USD, ETH-USD, XRP-USD, LTC-USD, BCH-USD, ADA-USD, XLM-USD, EOS-USD, TRX-USD, XMR-USD, DASH-USD, ETC-USD) with the lowest past one-month return and short the third with the highest, in equal weights with 100% per side.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's idea (buy recent losers, short recent winners) can be tested on large crypto pairs with daily prices. It differs from the main entry because it trades a different asset class, though it is only a loose transfer of a stock-level result.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The month-end calendar is the 24/7 crypto one. Check eligibility on the raw prices without forward-filling; take the previous month-end as the last row dated in the prior calendar month, and require that it is that month's final calendar day. The first decision can be 2017-12-31 (history for most coins starts 2017-11-09). Some series (for example EOS-USD after its rebranding) may stop or go stale, so NaNs and flat prices must simply drop the coin. Break ties in returns by ticker name so the result is deterministic. Always return a full set of target weights on each month-end, with zeros for coins not held, so that dropped positions are closed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-monthly-reversal-brown-2025 --match yes` (or `--match no --note "..."`)
