# LLM Question-Based Outlook Scores for Predicting Target-Price Revisions (`llm-outlook-scores-tp-revision-kim-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Multidimensional Views Behind Target-Price Revisions: An LLM-Based Representation of Analyst Outlooks (Kiyoun Kim, Sung-Yeon Nathan Lim, 2026). https://arxiv.org/abs/2611.04119
- Found by: arxiv (`arxiv:2611.04119`); text used: arXiv HTML (https://arxiv.org/html/2611.04119)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper predicts subsequent analyst target-price revisions from LLM-scored sell-side report text. It does not test a trading strategy, and its core signal needs proprietary report text and target-price histories that no free daily price series can supply.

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
      `python -m pipeline review llm-outlook-scores-tp-revision-kim-2026 --match yes` (or `--match no --note "..."`)
