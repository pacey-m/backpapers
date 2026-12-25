# Cross-Sectional Momentum across Commodity, Bond, Equity-Index and Currency Futures (`futures-xs-momentum-santos-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A ADIÇÃO DO FATOR DE RISCO MOMENTO AO MODELO DE PRECIFICAÇÃO DE ATIVOS DOS TRÊS FATORES DE FAMA e FRENCH APLICADO AO MERCADO ACIONÁRIO BRASILEIRO (José Odálio dos Santos, Rubéns Famá, Adriano Mussa, 2012). https://doi.org/10.5700/rege473
- Found by: openalex (`doi:10.5700/rege473#cross-sectional-momentum-in-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Cross-sectional momentum in futures: The same winners-minus-losers signal (12-month return skipping the latest month) across commodity, bond, equity-index and currency futures (for example CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, ZN=F, ZB=F, ES=F, NQ=F, 6E=F, 6J=F, 6A=F), long the top third and short the bottom third, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The momentum factor the paper studies (past winners minus past losers) can be tested on a cross-section of futures with daily settlement prices. It uses different instruments and asset classes from a stock-based main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample each column to calendar months taking the last non-missing close within that month (no forward fill across months). With month-end series m, where m[-1] is the decision month, signal = m[-2] / m[-13] - 1, so at least 13 monthly rows are needed. Use ratios only; do not rely on price levels. If a back-adjusted price at either end is zero or negative, treat that market as ineligible for that month. Return explicit zero weights for unselected markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-xs-momentum-santos-2012 --match yes` (or `--match no --note "..."`)
