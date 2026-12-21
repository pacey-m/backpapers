# Hurst-Exponent Regime Switch: Trend or Reversal on ETH and BTC (`hurst-regime-trend-reversal-eth-ahn-2024`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Ethereum 2.0 Hard Fork: Consensus Change and Market Efficiency (Joongho Ahn, Eojin Yi, Moonsoo Kim, 2024). https://doi.org/10.31585/jbba-7-2-(2)2024
- Found by: openalex (`doi:10.31585/jbba-7-2-(2)2024`); text used: open-access PDF (https://jbba.scholasticahq.com/article/120956.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a Hurst-exponent efficiency study, not a trading paper, but its measure (R/S Hurst exponent: persistent above 0.5, anti-persistent below) converts directly into a testable regime rule on daily crypto prices. This is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Both weights are zero until each coin has at least 251 closes. Use the same Hurst helper for both coins. If a block's standard deviation is zero, skip that block. Use the population standard deviation (ddof=0). A zero 20-day return gives weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hurst-regime-trend-reversal-eth-ahn-2024 --match yes` (or `--match no --note "..."`)
