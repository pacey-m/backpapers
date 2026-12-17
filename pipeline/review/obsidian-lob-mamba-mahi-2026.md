# Obsidian RYZ-Quant INT8 Mamba-LOB Microstructure Regime Trading (`obsidian-lob-mamba-mahi-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Obsidian RYZ-Quant: A Sub-Microsecond Quantized State-Space Architecture for Limit Order Book Microstructure Alpha, Hardware-Enforced PreTrade Risk Gating, and Ed25519 Cryptographic Trade Attestation (Abdullah S.M Mahi, 2026). https://doi.org/10.5281/zenodo.24561174
- Found by: openalex (`doi:10.5281/zenodo.24561174`); text used: open-access PDF (https://zenodo.org/records/24561175/files/Obsidian%20RYZ-Quant%20%E2%80%94%20Sub-Microsecond%20Quantized%20State-Space%20Architecture%20for%20Algorithmic%20Trading%20&%20Cryptographic%20Trade%20Attestation.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy needs 10-level limit order book data, tick-level order flow (VPIN, Hawkes intensities) and a trained neural network running at microsecond latency. None of this can be built from free daily or 1-minute price bars, and the paper gives no tradable rule derivable from prices alone.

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
      `python -m pipeline review obsidian-lob-mamba-mahi-2026 --match yes` (or `--match no --note "..."`)
