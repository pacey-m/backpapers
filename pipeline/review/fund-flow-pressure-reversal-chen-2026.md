# Mutual Fund Flow Price Pressure and Its Reversal (`fund-flow-pressure-reversal-chen-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: The Execution Gap of Trading Mutual Funds (Huaizhi Chen, Umit G. Gurun, Dominik Rösch, Sayat Baronyen, 2026). https://doi.org/10.2139/ssrn.7683059
- Found by: ssrn (`doi:10.2139/ssrn.7683059`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The tradable idea is that flow-driven price pressure in stocks held by equity mutual funds partly reverses over the next few days. Both the signal (daily fund flows) and the stock set it applies to (the funds' net holdings) need fund-flow and holdings data that no free price series provides.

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
      `python -m pipeline review fund-flow-pressure-reversal-chen-2026 --match yes` (or `--match no --note "..."`)
