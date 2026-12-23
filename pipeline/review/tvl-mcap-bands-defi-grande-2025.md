# TVL/MCAP Band Crossovers on DeFi Tokens (`tvl-mcap-bands-defi-grande-2025`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Trust as a driver in the DeFi market: Leveraging TVL/MCAP bands as confidence indicators to anticipate price movements (Mar Grande, J. Borondo, 2025). https://doi.org/10.1016/j.frl.2024.106705
- Found by: openalex (`doi:10.1016/j.frl.2024.106705`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the ratio of a DeFi token's total value locked (TVL) to its market cap, which needs on-chain TVL data that no Yahoo daily price series provides. A price-only proxy would not test the paper's idea.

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
      `python -m pipeline review tvl-mcap-bands-defi-grande-2025 --match yes` (or `--match no --note "..."`)
