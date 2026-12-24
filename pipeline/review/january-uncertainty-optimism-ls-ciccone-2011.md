# January Optimism: High-Uncertainty Stocks Long in January, Short the Rest of the Year (`january-uncertainty-optimism-ls-ciccone-2011`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Investor Optimism, False Hopes and the January Effect (Stephen J. Ciccone, 2011). https://doi.org/10.1080/15427560.2011.602197
- Found by: openalex (`doi:10.1080/15427560.2011.602197`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a calendar-conditioned trade on high-uncertainty stocks: they are bid up in January and underperform for the rest of the year. Analyst forecast dispersion is unavailable, but trailing volatility can stand in as the uncertainty proxy, using S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision: if the date's month is 12, the target is January with long on the high-volatility quintile and short on the low-volatility quintile. Otherwise the sides are reversed. Drop stocks with insufficient history. Weights: +1/n on each long name and -1/n on each short name, where n is the quintile size.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-uncertainty-optimism-ls-ciccone-2011 --match yes` (or `--match no --note "..."`)
