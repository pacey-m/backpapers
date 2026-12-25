# High-Yield Currency Carry (Hot-Money Carry Trade) in G10 (`carry-g10-hotmoney-gaulard-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The "hot money" phenomenon in Brazil (Mylène Gaulard, 2012). https://doi.org/10.1590/s0101-31572012000300002
- Found by: openalex (`doi:10.1590/s0101-31572012000300002`); text used: abstract only (open-access PDF: HTTP 403 for https://www.scielo.br/j/rep/a/n6yCHdm3YvgBKJLsjRczSfR/?lang=en&format=pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a descriptive study of Brazil's carry-trade capital inflows. Its only tradable idea is going long high-interest currencies and short low-interest ones. Brazilian real is not available, so I test it as a G10 carry strategy, from the abstract only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's per-pair interest-rate difference on the decision date. If a currency has no rate data on a date, exclude it from the ranking. Weights are 0.30 per selected currency, with the sign convention for USD_XXX pairs as described in the rules.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-g10-hotmoney-gaulard-2012 --match yes` (or `--match no --note "..."`)
