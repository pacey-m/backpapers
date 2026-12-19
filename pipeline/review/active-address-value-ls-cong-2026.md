# Crypto Value Factor from Active Addresses to Market Cap (`active-address-value-ls-cong-2026`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: Crypto Value, Factor Pricing, and Market Segmentation (Lin William Cong, George Andrew Karolyi, Ke Tang, Weiyi Zhao, 2026). https://doi.org/10.1287/mnsc.2024.05875
- Found by: openalex (`doi:10.1287/mnsc.2024.05875`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is the ratio of active on-chain addresses to market cap. That needs blockchain activity data, and Yahoo daily prices cannot supply it or approximate it. The paper's other factors (market, size, momentum) are only supporting factors, and the market-cap data for size is also unavailable.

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
      `python -m pipeline review active-address-value-ls-cong-2026 --match yes` (or `--match no --note "..."`)
