# G10 Currency Carry Trade (High-Rate minus Low-Rate) (`fx-carry-mikhailov-2018`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: THE YIELD OF THE CARRY TRADE STRATEGY (A. Yu. Mikhailov, 2018). https://doi.org/10.26794/2587-5671-2018-22-3-52-63
- Found by: openalex (`doi:10.26794/2587-5671-2018-22-3-52-63`); text used: abstract only (open-access PDF: GET https://financetp.fa.ru/jour/article/download/658/491 failed: <urlopen error timed out>)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a currency carry trade (borrow in low-rate currencies, invest in high-rate ones), which can be tested directly with daily G10 currency pairs and their interest-rate differences. The emerging-market currencies the paper favours are not available, and only the abstract could be read, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Convert to a per-currency rate versus USD first, rank all ten (USD = 0), then map back to pair weights with the sign flipped for USD_XXX pairs. Sort by rate with currency code as the secondary key so ties are deterministic. If a pair's rate difference is missing on the decision date, leave that currency out of the ranking; if fewer than six currencies remain, hold nothing. Make sure floating-point rounding does not push the sum of absolute weights above 2 (for example, use a weight of 0.3333).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-mikhailov-2018 --match yes` (or `--match no --note "..."`)
