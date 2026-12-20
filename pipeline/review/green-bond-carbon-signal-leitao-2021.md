# Green Bond Lead Signal for the Carbon Market (`green-bond-carbon-signal-leitao-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Green bonds, sustainable development and environmental policy in the European Union carbon market (João Carlos Correia Leitão, Joaquim Ferreira, Ernesto D.R. Santibañez González, 2021). https://doi.org/10.1002/bse.2733
- Found by: openalex (`doi:10.1002/bse.2733`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/bse.2733)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives a directional link from green bonds, conventional bonds and energy commodities to carbon-market returns, which can be turned into a simple long/short carbon ETF rule from daily prices. It is a loose proxy built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The first decision is possible only once all four series have at least 270 sessions of history. Before that, hold cash. Weights for signal-only tickers must always be 0. Compute the volatility median over the rolling 20-session vol series of the previous 250 sessions, including the current one.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review green-bond-carbon-signal-leitao-2021 --match yes` (or `--match no --note "..."`)
