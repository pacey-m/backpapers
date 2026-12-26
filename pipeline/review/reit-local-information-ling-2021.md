# Local Information Advantage in REIT Ownership (`reit-local-information-ling-2021`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: The Geography of Real Property Information and Investment: Firm Location, Asset Location and Institutional Ownership (David C. Ling, Chongyu Wang, Tingyu Zhou, 2021). https://doi.org/10.1111/1540-6229.12294
- Found by: openalex (`doi:10.1111/1540-6229.12294`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper links institutions' tilts toward geographically close REITs to better performance, but building that tilt needs each REIT's headquarters and property locations plus institution-level holdings. No free daily price series can provide or approximate these.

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
      `python -m pipeline review reit-local-information-ling-2021 --match yes` (or `--match no --note "..."`)
