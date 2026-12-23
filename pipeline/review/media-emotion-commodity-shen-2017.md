# Media-Based Emotion Indices Predicting Commodity Returns (`media-emotion-commodity-shen-2017`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: News and social media emotions in the commodity market (Jiancheng Shen, Mohammad Najand, Feng Dong, Wu He, 2017). https://doi.org/10.1108/rbf-09-2016-0060
- Found by: openalex (`doi:10.1108/rbf-09-2016-0060`); text used: abstract only (open-access PDF: HTTP 403 for https://digitalcommons.odu.edu/context/finance_facpubs/article/1016/viewcontent/RBF_09_2016_0060.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is a proprietary index of commodity-specific optimism, fear and joy built from textual analysis of newswires, internet news and social media. No free daily price series can approximate it. The paper is also a predictability study (TGARCH/VAR), not a trading rule.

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
      `python -m pipeline review media-emotion-commodity-shen-2017 --match yes` (or `--match no --note "..."`)
