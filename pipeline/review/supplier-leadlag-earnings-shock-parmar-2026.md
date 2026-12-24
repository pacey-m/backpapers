# Supplier Drift After Customer Earnings-Day Shocks (`supplier-leadlag-earnings-shock-parmar-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Supply Chain Lead-Lag Alpha via SEC 10-K/10-Q Textual Embeddings and Cross-asset Earnings Drift (Paresh Parmar, 2026). https://doi.org/10.2139/ssrn.7816078
- Found by: ssrn (`doi:10.2139/ssrn.7816078`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its core idea is that a customer's earnings-day shock drifts into its supplier's stock. The stock prices can be tested with a price-shock proxy for earnings days on well-known customer-supplier pairs, with low confidence.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract only: baseline long-short Sharpe 0.036 and annualized net return 0.63% (2019-2025). This is not for a specification identical to ours, so it is left out of the figures.

## Notes from extraction to coding
Use the 60 prior daily returns excluding the current day for s. If a supplier or customer has fewer than 61 sessions of history, skip the pair. Positions are held through 'no change' on days without a signal. A new shock in a pair with an open position resets the entry date. Weights are 0 for customers. APTV listed in 2015 as Delphi Automotive PLC, so it has a long history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review supplier-leadlag-earnings-shock-parmar-2026 --match yes` (or `--match no --note "..."`)
