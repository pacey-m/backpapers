# Point-in-Time LLM Headline Sentiment Long-Short on Crypto (`llm-headline-index-crypto-ls-senkevich-2026`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: The flow, not the headline: point-in-time LLM sentiment and the cross-section of cryptocurrency returns * (ALEKSANDR SENKEVICH, 2026). https://doi.org/10.2139/ssrn.7669918
- Found by: ssrn (`doi:10.2139/ssrn.7669918`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a daily index of LLM-scored crypto news headlines. No free daily price series carries it, and headline text and scores cannot be rebuilt point in time from prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 2.21, annual return: None, annual vol: None
- Where: Abstract: gross Sharpe of the long-short sort held until the signal leaves its group (21.0 bps a day gross).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review llm-headline-index-crypto-ls-senkevich-2026 --match yes` (or `--match no --note "..."`)
