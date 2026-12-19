# Earnings Volatility Premium on the Warsaw Stock Exchange (`earnings-volatility-premium-zimny-2026`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: The Impact of Earnings Volatility on Stock Market Risk and Investment Efficiency (Artur Zimny, 2026). https://doi.org/10.18778/2391-6478.4.52.01
- Found by: openalex (`doi:10.18778/2391-6478.4.52.01`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the volatility of accounting ROA and ROE over about 15 years for Warsaw-listed firms, which needs company financial statements that no free daily price series provides. The paper is a cross-sectional regression study, and the implied rule (hold firms with higher earnings volatility) cannot be built from prices.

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
      `python -m pipeline review earnings-volatility-premium-zimny-2026 --match yes` (or `--match no --note "..."`)
