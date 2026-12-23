# Optimal Entry/Exit Thresholds under an Exponential OU Model (`xou-switching-thresholds-leung-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Optimal Multiple Trading Times Under the Exponential OU Model with Transaction Costs (Tim Leung, Xin Li, Zheng Wang, 2015). https://doi.org/10.1080/15326349.2015.1058717
- Found by: openalex (`doi:10.1080/15326349.2015.1058717`); text used: open-access PDF (https://arxiv.org/pdf/1504.04682), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mostly theory, but it derives an explicit buy-low/sell-high entry and exit rule for a mean-reverting price under fixed costs. That rule can be fitted on daily closes with numpy and traded as entry/exit signals on liquid ETFs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Work in per-session units. Keep the numerical integration small: a u grid of about 2000 points on (0, 12), and cache F/G evaluations over the x grid, which should cover theta ± 5 stationary std. If the root-finding or grid search fails, treat the ETF as ineligible. Hold state (in position or not) per ETF with entry tracking; return 'no change' when there is no signal. Skip ETFs with fewer than 500 sessions of history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review xou-switching-thresholds-leung-2015 --match yes` (or `--match no --note "..."`)
