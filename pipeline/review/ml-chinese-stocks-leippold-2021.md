# Machine Learning Return Prediction in the Chinese Stock Market (`ml-chinese-stocks-leippold-2021`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: Machine learning in the Chinese stock market (Markus Leippold, Qian Wang, Wenyu Zhou, 2021). https://doi.org/10.1016/j.jfineco.2021.08.017
- Found by: openalex (`doi:10.1016/j.jfineco.2021.08.017`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0304405X21003743/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's strategy ranks individual Chinese A-shares with machine-learning models trained on a large set of characteristics, with liquidity and turnover as the strongest predictors. Free daily adjusted closes cannot supply volume or turnover, fundamentals or the Chinese stock universe, so even a loose proxy would not test the paper's idea.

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
      `python -m pipeline review ml-chinese-stocks-leippold-2021 --match yes` (or `--match no --note "..."`)
