# Latin America Lead-Lag Signal for Emerging Asia ETF (`latam-leadlag-em-asia-saha-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Market Interdependence and Shock Transmission between Sustainable and Conventional Equity Indices across Emerging Markets: Evidence from the COVID-19 Pandemic (Siddhartha Sankar Saha, Moumita Gupta, 2026). https://doi.org/10.62823/ijira.9760
- Found by: openalex (`doi:10.62823/ijira.9760`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is an econometric study (cointegration, Granger causality, IRF), but it finds Latin America to be the most influential region in short-run, transitory causal links. That can be turned into a simple lead-lag trading rule on regional emerging-market ETFs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the ILF return from the decision date's close versus the prior close. If either price is missing, return the previous weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review latam-leadlag-em-asia-saha-2026 --match yes` (or `--match no --note "..."`)
