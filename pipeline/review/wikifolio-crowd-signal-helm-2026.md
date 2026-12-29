# Wikifolio Crowd Signal (Maximale Crowd) (`wikifolio-crowd-signal-helm-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: How Wise Is the Crowd? Timing and Selection Skill of Retail Social-Trading Portfolios (Christopher Helm, 2026). https://doi.org/10.6084/m9.figshare.34781523
- Found by: openalex (`doi:10.6084/m9.figshare.34781523`); text used: full text (https://figshare.com/articles/preprint/How_Wise_Is_the_Crowd_Timing_and_Selection_Skill_of_Retail_Social-Trading_Portfolios/34781523/1/files/70636383.pdf), read in memory, references and proofs removed (2,878 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's strategy (Maximale Crowd) takes its signals from the trade histories and holdings of individual wikifolio.com portfolios, which our price data does not contain.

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
      `python -m pipeline review wikifolio-crowd-signal-helm-2026 --match yes` (or `--match no --note "..."`)
