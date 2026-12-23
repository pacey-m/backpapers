# Economic Policy Uncertainty as a Return Predictor and Risk Factor (`epu-forecast-beta-brogaard-2015`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: The Asset-Pricing Implications of Government Economic Policy Uncertainty (Jonathan Brogaard, Andrew L. Detzel, 2015). https://doi.org/10.1287/mnsc.2014.2044
- Found by: openalex (`doi:10.1287/mnsc.2014.2044`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the news-based Economic Policy Uncertainty index, which is built from newspaper text and is not a Yahoo-tradable price series. The paper also controls for implied volatility, so a VIX proxy would test a different effect. The EPU-beta portfolios additionally need the Fama-French 25 portfolios and factor regressions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review epu-forecast-beta-brogaard-2015 --match yes` (or `--match no --note "..."`)
