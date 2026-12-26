# G10 Currency Carry Trade Against the US Dollar (`carry-berge-2011`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Currency Carry Trades (Travis J. Berge, Òscar Jordà, Alan M. Taylor, 2011). https://doi.org/10.1086/658309
- Found by: openalex (`doi:10.1086/658309`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w16491)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper studies currency carry trades, which can be tested directly with daily G10 currency pairs and their interest-rate differentials. Only an abstract-level excerpt was available, so the exact portfolio construction is our assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
A long position in any pair, including the USD_XXX ones, earns that pair's interest-rate difference, so the weight is simply sign(difference)/9 for every pair with no inversion. No price lookback is needed, so the first decision can be taken at the first month-end with a rate available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-berge-2011 --match yes` (or `--match no --note "..."`)
