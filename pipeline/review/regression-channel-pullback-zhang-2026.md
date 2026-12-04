# Rising Regression Channel Bought at Its Lower Band (`regression-channel-pullback-zhang-2026`)

- Outcome: **published** on 2026-12-04 (AI-generated, unverified)
- Paper: Testing the Premises Behind Popular Technical-Analysis Scripts under Pre-Registration (Henry Zhang, 2026). https://arxiv.org/abs/2612.02302
- Found by: arxiv (`arxiv:2612.02302`); text used: arXiv HTML (https://arxiv.org/html/2612.02302)
- Model: claude-opus-5-5
- Decision: replicate. The paper pre-registers many rules computed only from daily price bars. The regression-channel premise (P2) is its central, best-documented case, and it can be computed from daily adjusted closes of the paper's own US-listed names. Its other premises and claims are listed separately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Section 6.2 reports, for P2 on unadjusted bars, a discovery-split (2019-04 to 2023-08) Sharpe of 1.655 and a validation-split (2023-09 to 2025-02) Sharpe of -2.589. These are per-split Sharpes, not one full-sample figure, so none is entered. Table 1 gives net session-weighted means: +14.72 bps per session in discovery and -22.64 bps in validation on adjusted bars.

## Notes from extraction to coding
Before a name has 20 valid closes, it cannot qualify. Compute the regression with numpy (polyfit or the closed-form slope). Compute R-squared as 1 - SS_res/SS_tot; if SS_tot is 0, the name does not qualify. Return the full equal-weight vector every day, with zeros for non-qualifying names; there is no 'no change' path. Each name's features use only its own price history. Skip a name if its close is NaN on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review regression-channel-pullback-zhang-2026 --match yes` (or `--match no --note "..."`)
