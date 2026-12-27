# Sentiment-Conditioned Investor Flow Timing in Saudi Sectors (`sentiment-flows-alburaythin-2026`)

- Outcome: **not_replicable** on 2026-12-27 (AI-generated, unverified)
- Paper: Do Investors Time the Market? The Moderating Role of Sentiment in the Saudi Stock Market (Yazeed Alburaythin, 2026). https://doi.org/10.5281/zenodo.25631875
- Found by: openalex (`doi:10.5281/zenodo.25631875`); text used: open-access PDF (https://zenodo.org/records/25631876/files/5-.pdf), read in memory, references and proofs removed (4,710 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The implied strategy relies on monthly net buying by institutional and individual investors in each Saudi sector, combined with a survey-based consumer sentiment index. Free daily price series cannot supply or reasonably approximate either input.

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
      `python -m pipeline review sentiment-flows-alburaythin-2026 --match yes` (or `--match no --note "..."`)
