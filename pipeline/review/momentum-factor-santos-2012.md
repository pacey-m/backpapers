# Momentum Factor (Winners Minus Losers) from a Brazilian Four-Factor Study (`momentum-factor-santos-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A ADIÇÃO DO FATOR DE RISCO MOMENTO AO MODELO DE PRECIFICAÇÃO DE ATIVOS DOS TRÊS FATORES DE FAMA e FRENCH APLICADO AO MERCADO ACIONÁRIO BRASILEIRO (José Odálio dos Santos, Rubéns Famá, Adriano Mussa, 2012). https://doi.org/10.5700/rege473
- Found by: openalex (`doi:10.5700/rege473`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests a four-factor pricing model whose added momentum factor is itself a tradable long-short winners-minus-losers portfolio that daily stock prices can reproduce. Brazilian stocks are not available without survivorship bias, so it is tested on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the price window by taking the last available close in each calendar month; the decision date is the current month-end t. The 13 month-ends needed span about 273 sessions. Do not forward-fill across months for stocks with no price in month t-1 or t-12. If fewer than 10 stocks are eligible, return all-zero weights. Make sure floating-point rounding does not push the sum of absolute weights above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-factor-santos-2012 --match yes` (or `--match no --note "..."`)
