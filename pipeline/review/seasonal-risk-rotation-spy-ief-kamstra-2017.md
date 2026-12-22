# Seasonal Risk-Aversion Rotation: SPY vs IEF (`seasonal-risk-rotation-spy-ief-kamstra-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Seasonal Asset Allocation: Evidence from Mutual Fund Flows (Mark J. Kamstra, Lisa A. Kramer, Maurice David Levi, Russ R. Wermers, 2017). https://doi.org/10.1017/s002210901600082x
- Found by: openalex (`doi:10.1017/s002210901600082x`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/06BB18462CC138CD003DBB358BA922A9/S002210901600082Xa.pdf/div-class-title-seasonal-asset-allocation-evidence-from-mutual-fund-flows-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper documents a seasonal rotation of investor flows from risky to safe funds in autumn and back in spring. That can be traded as a monthly equity-versus-Treasury allocation driven by the paper's own monthly onset/recovery values, using ETF closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hardcode the OR table by calendar month. At each month-end decision date, use the OR of the following month. Weights are computed from that value only, with no history needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review seasonal-risk-rotation-spy-ief-kamstra-2017 --match yes` (or `--match no --note "..."`)
