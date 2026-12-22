# Option-Augmented ML Forecasts for Crypto Directional and Straddle Trading (`option-features-ml-crypto-djanga-2026`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Learning from Options: Machine Learning Forecasts and Economic Gains in Cryptocurrency Underlying Markets (Emmanuel Djanga, Mihai Cucuringu, Maria Grith, Leandro Sánchez-Betancourt, 2026). https://doi.org/10.2139/ssrn.7804099
- Found by: ssrn (`doi:10.2139/ssrn.7804099`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is option-derived variables (trade-implied dealer exposures, bid-ask spreads, put-call ratios) used with intraday machine-learning forecasts. Free daily closes cannot supply these, and the straddle strategies also need option prices. The paper's own conclusion is that the option-augmented strategies do not beat spot-only ones, so there is no usable edge to approximate.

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
      `python -m pipeline review option-features-ml-crypto-djanga-2026 --match yes` (or `--match no --note "..."`)
