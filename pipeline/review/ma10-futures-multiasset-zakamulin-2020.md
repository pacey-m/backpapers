# 10-Month MA Long/Short Trend on Multi-Asset Futures (`ma10-futures-multiasset-zakamulin-2020`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Trend following with momentum versus moving averages: a tale of differences (Valeriy Zakamulin, Javier Giner, 2020). https://doi.org/10.1080/14697688.2020.1716057
- Found by: openalex (`doi:10.1080/14697688.2020.1716057#ma-trend-rule-on-futures-across-asset-classes`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/14697688.2020.1716057?needAccess=true)
- One of several strategies in this paper: MA trend rule on futures across asset classes: Apply the 10-month MA rule (long if the month-end price is above its 10-month average, otherwise short) to equity index (ES, NQ), Treasury (ZN, ZB), energy (CL), metals (GC, HG) and currency (6E, 6J) futures, with equal-risk weights, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The 10-month moving-average trend rule can be applied to a basket of CME futures across asset classes using daily settlement prices, which gives a long-short trend entry distinct from the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end sessions to build the 10-point series. The first decision needs 10 month-ends and 60 daily returns. Prices are back-adjusted, so use only ratios and averages, not levels across the roll. The weights always sum to 1.5 in absolute value.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma10-futures-multiasset-zakamulin-2020 --match yes` (or `--match no --note "..."`)
