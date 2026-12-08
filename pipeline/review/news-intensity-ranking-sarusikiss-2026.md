# News-Intensity Ranking of Next-Day U.S. Stock Returns (`news-intensity-ranking-sarusikiss-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Feature compatibility in news-conditioned daily U.S. equity prediction: News intensity, reversal exposure and the limits of external validity (László Sarusi-Kiss, András London, 2026). https://doi.org/10.1016/j.jfds.2026.100212
- Found by: openalex (`doi:10.1016/j.jfds.2026.100212`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S2405918826000371/pdf)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's signal is a model trained on firm-level FinBERT-scored news headlines, and its predictive power comes mainly from the daily headline count per stock. Free daily price data cannot supply headline counts or tone, even approximately.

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
      `python -m pipeline review news-intensity-ranking-sarusikiss-2026 --match yes` (or `--match no --note "..."`)
