# Hysteresis Factor Signals with Order Book Imbalance and Pyramiding (`schmitt-ofi-pyramiding-hashimoto-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Eliminating Polarity Hallucinations and Order Book Horizon Truncation Bias in Autonomous Multi-Agent Quantitative Systems: Schmitt-Trigger Factor Ontologies, Scroll-Out Resistant Deep OFI, and Slippage-Proof Pyramiding (Katsutoshi Hashimoto, 2026). https://doi.org/10.2139/ssrn.7684736
- Found by: ssrn (`doi:10.2139/ssrn.7684736`); text used: full text (https://zenodo.org/records/23935930/files/Hashimoto_2026_Lumina_Quantitative_Microstructure_Whitepaper.pdf), read in memory, references and proofs removed (1,230 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper describes a trading architecture whose entries, position adds and filters depend on live Level 2 order book snapshots and on a factor set with fundamental inputs that it never fully lists. Daily or 1-minute prices cannot reproduce these signals.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review schmitt-ofi-pyramiding-hashimoto-2026 --match yes` (or `--match no --note "..."`)
