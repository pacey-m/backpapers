# Chinese Retail Order Flow by Account Size as a Return Predictor (`retail-account-size-flow-china-jones-2024`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Retail Trading and Return Predictability in China (Charles M. Jones, Donghui Shi, Xiaoyan Zhang, Xinran Zhang, 2024). https://doi.org/10.1017/s0022109024000085
- Found by: openalex (`doi:10.1017/s0022109024000085`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal is net buying by Chinese retail investors grouped by account size, built from proprietary account-level trade data. No free daily price series can approximate that, and the universe is Chinese A-shares, which the engine does not offer.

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
      `python -m pipeline review retail-account-size-flow-china-jones-2024 --match yes` (or `--match no --note "..."`)
