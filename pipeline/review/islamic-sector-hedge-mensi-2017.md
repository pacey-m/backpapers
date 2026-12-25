# Shariah-Screened Equities Hedged with Conventional Sectors (`islamic-sector-hedge-mensi-2017`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Analysing dynamic linkages and hedging strategies between Islamic and conventional sector equity indexes (Walid Mensi, Shawkat M. Hammoudeh, Ahmet Şensoy, Seong‐Min Yoon, 2017). https://doi.org/10.1080/00036846.2016.1240349
- Found by: openalex (`doi:10.1080/00036846.2016.1240349`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a time-varying hedge of Islamic equity exposure with conventional sector equities, estimated from returns alone. It can be tested loosely by using a Shariah-compliant US equity ETF for the Islamic leg and sector ETFs for the hedge.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align returns on common dates and drop sessions where HLAL has no price before taking the last 126 returns (127 prices). Do not forward-fill HLAL from before its listing. HLAL traded thinly early on, so a missing latest price should mean 'no change'. If a sector variance is zero or not finite, set that h_j to 0. The publication year is taken as 2017 (journal issue); the paper appeared online in 2016.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review islamic-sector-hedge-mensi-2017 --match yes` (or `--match no --note "..."`)
