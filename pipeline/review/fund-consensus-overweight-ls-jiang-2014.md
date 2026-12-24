# Mutual Fund Consensus Overweight Minus Underweight Spread (`fund-consensus-overweight-ls-jiang-2014`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Information Content When Mutual Funds Deviate from Benchmarks (Hao Jiang, Marno Verbeek, Yu Wang, 2014). https://doi.org/10.1287/mnsc.2013.1847
- Found by: openalex (`doi:10.1287/mnsc.2013.1847`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the consensus active over- or underweight of each stock across active mutual funds relative to their benchmarks. That requires quarterly fund holdings and benchmark constituent weights, which no free daily price series provides, even approximately.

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
      `python -m pipeline review fund-consensus-overweight-ls-jiang-2014 --match yes` (or `--match no --note "..."`)
