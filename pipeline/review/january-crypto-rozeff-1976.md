# January Effect in Crypto (`january-crypto-rozeff-1976`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Capital market seasonality: The case of stock returns (Michael S. Rozeff, William R. Kinney, 1976). https://doi.org/10.1016/0304-405x(76)90028-3
- Found by: openalex (`doi:10.1016/0304-405x(76)90028-3#january-effect-in-crypto`); text used: abstract only (no open full text)
- One of several strategies in this paper: January effect in crypto: Apply the same January-only calendar rule to an equal-weighted long position in BTC-USD, ETH-USD and LTC-USD, in cash for the rest of the year, with daily evaluation on the crypto calendar.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The January-only calendar rule needs only dates and daily closes, and applying it to BTC, ETH and LTC tests the effect on a different asset class from the main entry. It is a loose out-of-market extension of the paper, not a replication of its stock-market test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the decision date plus pd.Timedelta(days=2) and test .month == 1. No price lookback is needed beyond a current price. 'Nothing held' means all three positions are zero: then enter; otherwise return 'no change' while the position is wanted. If the backtest's first decision already falls inside the window (for example 2018-01-01), enter immediately. If a coin has no valid price on the entry date, split the weight equally among those that do. Outside the window, return zero weights, or 'no change' if already flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-crypto-rozeff-1976 --match yes` (or `--match no --note "..."`)
