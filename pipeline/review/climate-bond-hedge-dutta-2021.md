# Climate Bonds Hedged Against US Equities with a Dynamic Hedge Ratio (`climate-bond-hedge-dutta-2021`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Climate bond, stock, gold, and oil markets: Dynamic correlations and hedging analyses during the COVID-19 outbreak (Anupam Dutta, Elie I. Bouri, Md Hasib Noor, 2021). https://doi.org/10.1016/j.resourpol.2021.102265
- Found by: openalex (`doi:10.1016/j.resourpol.2021.102265`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's hedging analysis implies a tradable position: climate bonds hedged against US equities with a time-varying hedge ratio. It can be tested with a green bond ETF and SPY on daily closes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe is GRNB and SPY. GRNB starts in March 2017, so drop dates where either price is missing before computing returns (do not forward-fill across the pre-listing period). The 126-pair minimum lets the strategy trade from about the start of 2018. If the SPY weighted variance is zero or not finite, return all-zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review climate-bond-hedge-dutta-2021 --match yes` (or `--match no --note "..."`)
