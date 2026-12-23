# Dependence-Aware Minimum-Risk Multi-Asset Allocation (Vine Copula Proxy) (`vine-copula-minrisk-alloc-gruber-2015`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Sequential Bayesian Model Selection of Regular Vine Copulas (Lutz Gruber, Claudia Czado, 2015). https://doi.org/10.1214/14-ba930
- Found by: openalex (`doi:10.1214/14-ba930`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a statistical methodology for vine-copula selection, and only its portfolio-allocation example is tradable. From the abstract alone, the closest implementable version is a dependence-aware minimum-risk allocation over multi-asset ETFs, flagged as a loose, low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pandas and numpy only. Drop days with NaN in any column of the window. For the projected-gradient step, project onto the capped simplex (sum = 1, 0 <= w <= 0.4) by bisection on a shift, then clip. Use step size 1/(2*largest eigenvalue of Σ). If fewer than 250 returns are available, hold no change or stay in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vine-copula-minrisk-alloc-gruber-2015 --match yes` (or `--match no --note "..."`)
