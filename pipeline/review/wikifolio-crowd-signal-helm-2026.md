# Wikifolio Crowd Signal (Maximale Crowd) (`wikifolio-crowd-signal-helm-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: How Wise Is the Crowd? Timing and Selection Skill of Retail Social-Trading Portfolios (Christopher Helm, 2026). https://doi.org/10.6084/m9.figshare.34781523
- Found by: openalex (`doi:10.6084/m9.figshare.34781523`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's core signal is the aggregated buy and sell trades of top-ranked wikifolio.com social-trading portfolios, and no price series can stand in for those trades. The 52-week-high effect it mentions is only a control variable, not the strategy studied.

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
      `python -m pipeline review wikifolio-crowd-signal-helm-2026 --match yes` (or `--match no --note "..."`)
