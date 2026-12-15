# Retirement Flow Volatility Timing (`retirement-flow-vol-timing-bonaparte-2026`)

- Outcome: **not_replicable** on 2026-12-14 (AI-generated, unverified)
- Paper: The Great Reversal: Retirement Capital Flows and Stock Market Volatility (Yosef Bonaparte, 2026). https://doi.org/10.2139/ssrn.7821570
- Found by: ssrn (`doi:10.2139/ssrn.7821570`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's only signal is net retirement-plan flows (Federal Reserve Z.1 flow-of-funds data, annual), which no free Yahoo price series carries. The paper also states a volatility-prediction result rather than a trading rule, so any price-based proxy would not test its idea.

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
      `python -m pipeline review retirement-flow-vol-timing-bonaparte-2026 --match yes` (or `--match no --note "..."`)
