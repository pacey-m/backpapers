# Customer Order-Flow Persistence in Corporate Bonds (`order-flow-persistence-bonds-chalamandaris-2026`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: Customer order-flow persistence in corporate bonds — Bond-level trading and issuer-level return predictability (George Chalamandaris, Katerina Katsarou, Andrianos Ε. Tsekrekos, 2026). https://doi.org/10.1016/j.jbankfin.2026.107879
- Found by: openalex (`doi:10.1016/j.jbankfin.2026.107879`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is bond-level customer order flow (retail-sized buy and sell imbalances) from TRACE Enhanced transaction records. No free daily price series can reproduce this, even approximately.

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
      `python -m pipeline review order-flow-persistence-bonds-chalamandaris-2026 --match yes` (or `--match no --note "..."`)
