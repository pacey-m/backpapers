# Brazil Small-Minus-Big Size Spread (`brazil-size-spread-santos-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A ADIÇÃO DO FATOR DE RISCO MOMENTO AO MODELO DE PRECIFICAÇÃO DE ATIVOS DOS TRÊS FATORES DE FAMA e FRENCH APLICADO AO MERCADO ACIONÁRIO BRASILEIRO (José Odálio dos Santos, Rubéns Famá, Adriano Mussa, 2012). https://doi.org/10.5700/rege473
- Found by: openalex (`doi:10.5700/rege473#brazil-small-minus-big-size-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Brazil small-minus-big size spread: The paper's size factor in its own market: each month-end, hold EWZS (Brazil small caps) long at +100% of NAV and EWZ (Brazil large and mid caps) short at -100%, rebalancing monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's size factor (small minus big in Brazilian stocks) can be tested as a long-short spread between a Brazil small-cap ETF and a Brazil large/mid-cap ETF using daily prices. It is a market-neutral-style spread with its own signal and instruments, not a copy of a momentum or market exposure.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return constant weights {EWZS: 1.0, EWZ: -1.0} on every monthly decision date, including the first, provided both tickers have a price on that date. No lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review brazil-size-spread-santos-2012 --match yes` (or `--match no --note "..."`)
