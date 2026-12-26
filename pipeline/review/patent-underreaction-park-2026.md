# Underreaction to Sector-Level Patent Grants (`patent-underreaction-park-2026`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: Do Markets Underreact to Patent Information? Evidence across Technology Sectors (Yoonseok Park, 고봉찬, 2026). https://doi.org/10.35152/snusjb.2026.32.2.001
- Found by: openalex (`doi:10.35152/snusjb.2026.32.2.001`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The core signal is the change in US patent grants by technology sector, which cannot be computed or reasonably approximated from daily prices. A price-only proxy such as sector momentum would test a different idea.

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
      `python -m pipeline review patent-underreaction-park-2026 --match yes` (or `--match no --note "..."`)
