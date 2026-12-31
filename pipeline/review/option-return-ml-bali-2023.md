# Machine-Learning Long-Short Portfolios of Delta-Hedged Equity Options (`option-return-ml-bali-2023`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Option Return Predictability with Machine Learning and Big Data (Turan G. Bali, Heiner Beckmeyer, Mathis Moerke, Florian Weigert, 2023). https://doi.org/10.1093/rfs/hhad017
- Found by: openalex (`doi:10.1093/rfs/hhad017`); text used: full text (https://alexandria.unisg.ch/bitstreams/9adb2a1f-4952-4abf-949a-5a748a7b390e/download), read in memory, references and proofs removed (24,326 characters), cut to the first 200,000 of 276,579 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy trades delta-hedged options on individual US stocks, and its forecasts rely on option prices, implied volatilities, Greeks, open interest and a large set of accounting and other stock characteristics, none of which our data holds. The paper reports only monthly performance figures (Sharpe 1.28 and a 2.04% mean return for the nonlinear long-short portfolio before costs), so no annualised figure is recorded.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review option-return-ml-bali-2023 --match yes` (or `--match no --note "..."`)
