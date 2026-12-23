# Seasonal Variance Risk Premium: Short Volatility in Autumn-Winter (`vrp-sad-season-short-vol-kaplanski-2017`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Seasonality in Perceived Risk: A Sentiment Effect (Guy Kaplanski, Haim Levy, 2017). https://doi.org/10.1142/s2010139216500154
- Found by: openalex (`doi:10.1142/s2010139216500154`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a seasonal pattern in the variance risk premium that is highest in autumn and winter. A tradable proxy is to sell volatility only in those months using SVXY. This is implemented from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the month of the decision date: weight 1.0 if the month is Sep-Feb, else 0. SVXY has prices from 2011, so warm-up is fine. Long-only; no other instruments.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vrp-sad-season-short-vol-kaplanski-2017 --match yes` (or `--match no --note "..."`)
