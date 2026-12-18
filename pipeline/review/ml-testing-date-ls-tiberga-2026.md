# Machine-Learning Long-Short Stock Portfolios with Availability-Date Restriction (`ml-testing-date-ls-tiberga-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: The Anachronistic Testing-Date Bias of Machine Learning Strategies (Federico Tiberga, 2026). https://doi.org/10.2139/ssrn.7797920
- Found by: ssrn (`doi:10.2139/ssrn.7797920`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's long-short portfolios come from machine-learning models fitted to a large panel of firm characteristics (accounting and market data) across all US stocks. Daily adjusted prices cannot supply those inputs, and the exact model configurations are not available from the abstract.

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
      `python -m pipeline review ml-testing-date-ls-tiberga-2026 --match yes` (or `--match no --note "..."`)
