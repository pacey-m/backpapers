# Stationary-Bootstrap Max-Drawdown Risk Control on Multi-Asset ETFs (`bootstrap-mdd-risk-control-dichtl-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Snapshots of Bootstrapping and Bias: The Economic Costs of Misjudging Downside Risk (Derived from original PMR research written by Hubert Dichtl, Wolfgang Drobetz, Tizian Otto, and Tatjana Puhan using AI and an editor, 2026). https://doi.org/10.3905/snp.2026.jpm.070
- Found by: openalex (`doi:10.3905/snp.2026.jpm.070`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes risk control driven by stationary-bootstrap estimates of maximum drawdown. That can be implemented from daily ETF prices, with every detail assumed because only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy.random.default_rng(42) re-created on each decision date so results are deterministic. Stationary bootstrap: at each step, with probability 1/10 start a new block at a uniform random index, otherwise advance to the next index modulo 500. Vectorise across paths. If an ETF has fewer than 500 sessions of history at a decision date, give it weight 0. If estimated MDD is 0, use the full 0.25.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bootstrap-mdd-risk-control-dichtl-2026 --match yes` (or `--match no --note "..."`)
