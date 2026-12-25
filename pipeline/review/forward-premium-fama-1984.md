# Forward Premium Carry Trade Against the US Dollar (`forward-premium-fama-1984`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Forward and spot exchange rates (Eugene F. Fama, 1984). https://doi.org/10.1016/0304-3932(84)90046-1
- Found by: openalex (`doi:10.1016/0304-3932(84)90046-1`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's finding that forward premiums fail to predict, and tend to mispredict, spot exchange rate changes implies a standard carry trade. It can be tested directly with G10 currency pairs and their interest rates.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's interest-rate difference for each pair directly; its sign gives the weight's sign for both XXX_USD and USD_XXX pairs, so no inversion is needed. On each month-end, return a full set of target weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review forward-premium-fama-1984 --match yes` (or `--match no --note "..."`)
