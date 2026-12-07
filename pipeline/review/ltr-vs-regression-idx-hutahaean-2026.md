# Learning-to-Rank versus Regression for Concentrated Indonesian Stock Selection (`ltr-vs-regression-idx-hutahaean-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: What Does Learning-to-Rank Buy? Pairwise Ranking versus Pointwise Regression for Concentrated Long-Only Equity Selection on the Indonesia Stock Exchange (Garnett Hutahaean, 2026). https://doi.org/10.2139/ssrn.7685565
- Found by: ssrn (`doi:10.2139/ssrn.7685565`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy is a gradient-boosted learning-to-rank model (LambdaRank or squared-error boosting) trained on an unspecified feature set over purged walk-forward folds, applied to Indonesian stocks. A boosted-tree model cannot be built with numpy and pandas alone, the abstract does not name the features, and the engine has no survivorship-free Indonesian stock universe, so any test would be a different strategy rather than a proxy of this one.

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
      `python -m pipeline review ltr-vs-regression-idx-hutahaean-2026 --match yes` (or `--match no --note "..."`)
