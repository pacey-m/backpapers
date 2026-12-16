# Schmitt-Trigger Factor Ontology with Scroll-Out Resistant OFI and Safe Pyramiding (`schmitt-ofi-pyramiding-hashimoto-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: Eliminating Polarity Hallucinations and Order Book Horizon Truncation Bias in Autonomous Multi-Agent Quantitative Systems: Schmitt-Trigger Factor Ontologies, Scroll-Out Resistant Deep OFI, and Slippage-Proof Pyramiding (Katsutoshi Hashimoto, 2026). https://doi.org/10.2139/ssrn.7684736
- Found by: ssrn (`doi:10.2139/ssrn.7684736`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is a deep order-flow-imbalance estimator built from 0.12-second limit order book snapshots, which no free daily price series can supply. The factor and hysteresis parts rely on fundamental and credit-spread factors, and the abstract defines no concrete price-based rule to derive.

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
      `python -m pipeline review schmitt-ofi-pyramiding-hashimoto-2026 --match yes` (or `--match no --note "..."`)
