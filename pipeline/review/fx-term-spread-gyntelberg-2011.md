# FX Term Spread: Long Flat Yield Curves, Short Steep Yield Curves (`fx-term-spread-gyntelberg-2011`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: FX strategies in periods of distress (Jacob Gyntelberg, Andreas Schrimpf, 2011). https://econpapers.repec.org/article/bisbisqtr/1112e.htm
- Found by: openalex (`title:fx strategies in periods of distress#fx-term-spread-strategy`); text used: full text (https://www.bis.org/publications/fx-strategies-periods-distress_1.pdf), read in memory, references and proofs removed (4,679 characters)
- One of several strategies in this paper: FX term spread strategy: Each month, sort currencies on their yield-curve slope differential against the US, go long the 25% with the lowest term spreads and short the 25% with the highest, in equal weights. It needs long- and short-term interest rates for each country.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is each country's yield-curve slope relative to the US, which needs long-term government bond yields for every currency, and our data has only short-term rates abroad. This is a distinct signal from the carry entry, but carry or any other proxy in its place would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.051, annual vol: 0.081
- Where: Table 1, p. 34, 'Term spread' row: mean excess return and volatility per annum, January 1985 to September 2011, 25 currencies against the USD. The Sharpe ratio is shown only as a bar in Graph 2, with no number given.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-term-spread-gyntelberg-2011 --match yes` (or `--match no --note "..."`)
