# Investment-Minus-Consumption Sector ETF Spread (`imc-sector-etf-spread-kogan-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Firm Characteristics and Stock Returns: The Role of Investment-Specific Shocks (Leonid Kogan, Dimitris Papanikolaou, 2013). https://doi.org/10.1093/rfs/hht026
- Found by: openalex (`doi:10.1093/rfs/hht026#investment-minus-consumption-sector-etf-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Investment-minus-consumption sector ETF spread: Monthly: long investment-goods sector ETFs (XLK, XLI) and short consumption-goods sector ETFs (XLP, XLY) in equal weights, with gross exposure 1. This is a price-based proxy for the paper's investment-minus-consumption (IMC) factor.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The assigned sector-ETF proxy for the investment-minus-consumption factor can be built from daily ETF closes as a market-neutral long-short spread, distinct from the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Constant target weights each month-end: XLK +0.25, XLI +0.25, XLP -0.25, XLY -0.25. No signal, no history needed beyond the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review imc-sector-etf-spread-kogan-2013 --match yes` (or `--match no --note "..."`)
