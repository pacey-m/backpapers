# Short-Horizon Reversal in AI Agent Tokens (`agent-token-reversal-nguyen-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Risk Factors in AI Agent Token Pricing (Quoc Khanh Nguyen, 2026). https://doi.org/10.2139/ssrn.7713438
- Found by: ssrn (`doi:10.2139/ssrn.7713438`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The tested strategy is a daily long-short reversal across Virtuals Protocol AI-agent tokens, and the signal uses the part of returns that on-chain pool flows do not explain. These tokens launched in 2024 or later, are mostly not on Yahoo Finance, and their pool-flow data is on-chain only, so free daily price series cannot reproduce the signal or the universe.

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
      `python -m pipeline review agent-token-reversal-nguyen-2026 --match yes` (or `--match no --note "..."`)
