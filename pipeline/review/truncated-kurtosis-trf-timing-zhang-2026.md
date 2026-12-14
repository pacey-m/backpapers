# Tail Risk Factor Equity Exposure Timing (`truncated-kurtosis-trf-timing-zhang-2026`)

- Outcome: **not_replicable** on 2026-12-14 (AI-generated, unverified)
- Paper: The Tail Risk Premium in Index Options (Meng Zhang, Jose Olmo, 2026). https://doi.org/10.2139/ssrn.7771784
- Found by: ssrn (`doi:10.2139/ssrn.7771784`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal, the Tail Risk Factor, is built from prices of SPX options at many strikes (truncated kurtosis swaps). No free daily price series carries it, and the paper stresses that it differs from VIX or SKEW-type measures, so a proxy would not test the idea.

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
      `python -m pipeline review truncated-kurtosis-trf-timing-zhang-2026 --match yes` (or `--match no --note "..."`)
