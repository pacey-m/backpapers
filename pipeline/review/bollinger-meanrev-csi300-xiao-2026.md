# Bollinger Band Mean Reversion on CSI 300 (ASHR proxy) (`bollinger-meanrev-csi300-xiao-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Qualitative Comparison of Trend Following and Mean Reversion Strategy in CSI 300 Index under the View of Risk Adjusted Return in Different Market State (肖丽恒, 2026). https://doi.org/10.61173/fe11342
- Found by: openalex (`doi:10.61173/fe11342`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a Bollinger Band mean-reversion rule on the CSI 300 and a moving-average crossover rule. The mean-reversion rule can be tested on daily closes of a US-listed CSI 300 ETF (ASHR) with standard parameters.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track position state from the engine's entry info. On the first decision day, start flat. Need at least 20 closes before signaling. Use sample std (ddof=1).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bollinger-meanrev-csi300-xiao-2026 --match yes` (or `--match no --note "..."`)
