# Cross-Sectional Stock Momentum (DSE momentum test, S&P 500 proxy) (`momentum-dse-proxy-sp500-ahmed-2021`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Assessment of Capital Market Efficiency in COVID-19 (Fakrul Ahmed, 2021). https://doi.org/10.24018/ejbmr.2021.6.3.839
- Found by: openalex (`doi:10.24018/ejbmr.2021.6.3.839`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it names a momentum strategy and a weekend effect, and both can be tested with daily prices. The Dhaka Stock Exchange is not in the data, so the momentum rule is implemented on S&P 500 members as the closest liquid proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only members present on the decision date. Require at least 253 sessions of history. Round the decile size to at least 1 stock. Rebalance to fresh target weights each month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-dse-proxy-sp500-ahmed-2021 --match yes` (or `--match no --note "..."`)
