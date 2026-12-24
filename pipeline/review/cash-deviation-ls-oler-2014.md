# Insufficient and Excess Cash Deviation Long-Short (`cash-deviation-ls-oler-2014`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Implications of Insufficient and Excess Cash for Future Performance (Derek K. Oler, Marc P. Picconi, 2014). https://doi.org/10.1111/1911-3846.12012
- Found by: openalex (`doi:10.1111/1911-3846.12012`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the gap between a firm's actual cash and an optimal cash level estimated from accounting fundamentals, and the strategy is also combined with an accruals signal. Neither can be built from free daily prices.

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
      `python -m pipeline review cash-deviation-ls-oler-2014 --match yes` (or `--match no --note "..."`)
