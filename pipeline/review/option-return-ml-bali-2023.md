# Machine-Learning Long-Short Portfolios of Equity Options (`option-return-ml-bali-2023`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Option Return Predictability with Machine Learning and Big Data (Turan G. Bali, Heiner Beckmeyer, Mathis Moerke, Florian Weigert, 2023). https://doi.org/10.1093/rfs/hhad017
- Found by: openalex (`doi:10.1093/rfs/hhad017`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy sorts individual equity options into long-short portfolios using machine-learning forecasts built from option characteristics (implied volatility, Greeks, option-implied moments, open interest and similar). The engine has no options data, so the core signal cannot be computed or approximated from free daily prices.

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
      `python -m pipeline review option-return-ml-bali-2023 --match yes` (or `--match no --note "..."`)
