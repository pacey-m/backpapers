# Buyback Announcements Filtered by Board Composition (`buyback-board-diversity-evgeniou-2017`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Share Buybacks and Gender Diversity (Theodoros Evgeniou, Theo Vermaelen, 2017). https://doi.org/10.2139/ssrn.2814042
- Found by: openalex (`doi:10.2139/ssrn.2814042`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal requires dated share-buyback announcements and board data (female representation, directors' other board seats), none of which can be derived from price series. A buyback ETF would only test a generic buyback effect, not the paper's board-based signal.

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
      `python -m pipeline review buyback-board-diversity-evgeniou-2017 --match yes` (or `--match no --note "..."`)
