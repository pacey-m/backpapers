# G10 Carry Switched Off in Turbulent Currency Regimes (`fx-turbulence-carry-kritzman-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Regime Shifts: Implications for Dynamic Strategies (corrected) (Mark P. Kritzman, Sébastien Page, David Turkington, 2012). https://doi.org/10.2469/faj.v68.n3.3
- Found by: openalex (`doi:10.2469/faj.v68.n3.3#currency-turbulence-regime-filter-on-g10-carry`); text used: abstract only (no open full text)
- One of several strategies in this paper: Currency-turbulence regime filter on G10 carry: Apply a two-state Markov-switching model to the turbulence of G10 currency returns (EUR_USD, USD_JPY, GBP_USD, USD_CHF, AUD_USD, NZD_USD, USD_CAD, USD_NOK, USD_SEK). Hold a long-short carry portfolio (top three against bottom three interest rates) in calm regimes and go flat in turbulent ones, rebalancing weekly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Currency turbulence, a two-state Markov-switching filter and G10 carry can all be computed from daily currency rates and interest rates. Only the abstract is available, so the details are standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Write the Baum-Welch with scaled forward-backward recursions (or in log space) in numpy, with deterministic initialisation and no random numbers. Update the initial state probabilities in EM as usual. If the two starting means coincide or the variance of the observations is zero, hold no positions. If a state's total responsibility is near zero, keep its previous mean and variance. Weekly blocks are counted in sessions, not calendar weeks. The decision is stateless: it is recomputed from the history window each week. Rate differences are assumed to be base minus quote for each pair; check the engine's sign convention. If a rate difference is missing for any pair, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-turbulence-carry-kritzman-2012 --match yes` (or `--match no --note "..."`)
