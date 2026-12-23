# Factor Timing from Issuer-Repurchaser Characteristic Gaps (`issuer-repurchaser-factor-timing-greenwood-2012`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Share Issuance and Factor Timing (Robin Greenwood, Samuel Hanson, 2012). https://doi.org/10.1111/j.1540-6261.2012.01730.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2012.01730.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the gap between the characteristics of share-issuing and share-repurchasing firms. Computing it needs firm-level shares-outstanding, book equity and market-cap data that Yahoo daily prices cannot provide, even approximately.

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
      `python -m pipeline review issuer-repurchaser-factor-timing-greenwood-2012 --match yes` (or `--match no --note "..."`)
