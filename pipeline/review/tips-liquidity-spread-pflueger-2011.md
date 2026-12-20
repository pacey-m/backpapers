# TIPS vs Nominal Treasury Liquidity-Premium Spread (`tips-liquidity-spread-pflueger-2011`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: An Empirical Decomposition of Risk and Liquidity in Nominal and Inflation-Indexed Government Bonds (CAROLIN E. PFLUEGER, Luis M. Viceira, 2011). https://www.researchgate.net/profile/Luis_Viceira/publication/228315696_An_Empirical_Decomposition_of_Risk_and_Liquidity_in_Nominal_and_Inflation-Indexed_Government_Bonds/links/53ede8f10cf26b9b7dc63334.pdf
- Found by: openalex (`title:an empirical decomposition of risk and liquidity in nominal and inflation indexed government bonds`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It argues that a time-varying TIPS liquidity premium predicts excess bond returns, so I test a price-based proxy: a TIPS-versus-nominal Treasury relative-value spread that fades unusual cheapness or richness of TIPS.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 500 sessions of history for both ETFs; return no change or flat weights otherwise. Use a sample standard deviation (ddof=1) for the z-score.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tips-liquidity-spread-pflueger-2011 --match yes` (or `--match no --note "..."`)
