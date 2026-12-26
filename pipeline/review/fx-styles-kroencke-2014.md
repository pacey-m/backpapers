# Composite FX Style Portfolio: Carry, Momentum and Value (`fx-styles-kroencke-2014`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: International Diversification Benefits with Foreign Exchange Investment Styles (Tim Alexander Kroencke, Felix Schindler, Andreas Schrimpf, 2014). https://doi.org/10.1093/rof/rft047
- Found by: openalex (`doi:10.1093/rof/rft047`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's composite of FX carry, momentum and value styles can be built from daily G10 currency rates and interest differentials. Only the abstract is available, so the construction details are standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rank on the currency-in-USD series, not on raw pair prices, and flip the signs for the USD_XXX pairs both in the signals and in the final weights. Check the units of the engine's rate difference and express it as a fraction (3% = 0.03) before using it in the momentum signal. 'Sessions before' counts rows back from the decision date (offset 0 = decision date). If fewer than 681 rows are available, average whatever rows exist at offsets 551 and beyond. If there are none, leave the value style out (zero weights) and still divide the composite by 3. Skip a currency in a style if its signal is NaN. If fewer than 6 currencies are valid for a style, give that style zero weights. Break ranking ties by the fixed instrument order so results are deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-styles-kroencke-2014 --match yes` (or `--match no --note "..."`)
