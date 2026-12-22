# CoCo Pricing-Model Signals in European AT1 Bonds (`coco-model-signals-messina-2026`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Do CoCo Pricing Models Generate Trading Signals? Evidence from European AT1 Bonds (Luca Messina, 2026). https://doi.org/10.2139/ssrn.7808280
- Found by: ssrn (`doi:10.2139/ssrn.7808280`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signals (CoCo trigger-risk models built from CDS and equity-derivative inputs, plus bond-level momentum, liquidity and relative-value factors) are computed on daily dealer quotes for 273 individual AT1 bonds. No free Yahoo daily price series carries this data, even approximately.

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
      `python -m pipeline review coco-model-signals-messina-2026 --match yes` (or `--match no --note "..."`)
