# G10 Currency Value via Long-Term Reversal (`fxvalue-asness-2015`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Fact, Fiction, and Value Investing (Clifford S. Asness, Andrea Frazzini, Ronen Israel, Tobias J. Moskowitz, 2015). https://doi.org/10.3905/jpm.2015.42.1.034
- Found by: openalex (`doi:10.3905/jpm.2015.42.1.034#g10-fx-long-term-reversal-value`); text used: abstract only (no open full text)
- One of several strategies in this paper: G10 FX long-term reversal value: Monthly, long the G10 currency pairs with the weakest past ~2.5-year return and short the strongest, equal weights, as a price-only proxy for currency value.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A currency value signal proxied by long-term spot reversal needs only daily G10 exchange rates, which the engine provides. It is distinct from a stock-based value strategy in both instruments and signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Forward-fill any isolated missing closes before computing the signal. The lookback is price[-1] / price[-651] - 1, so 651 rows are needed. Sort the ten currencies by (return, currency code) so ties are deterministic. Positions earn or pay rollover through the engine; do not add carry to the signal. Return all nine pairs on every decision date, with 0 for unselected ones.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fxvalue-asness-2015 --match yes` (or `--match no --note "..."`)
