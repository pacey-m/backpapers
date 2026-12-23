# Government Debt Maturity Gap-Filling Bond Timing (`gap-filling-maturity-timing-greenwood-2010`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: A Gap‐Filling Theory of Corporate Debt Maturity Choice (Robin Greenwood, Samuel Hanson, Jeremy C. Stein, 2010). https://doi.org/10.1111/j.1540-6261.2010.01559.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2010.01559.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal is the share of short-term debt in total government debt, together with corporate issuance of long-term debt, and no Yahoo price series carries either. Treasury maturity-structure and corporate issuance data are not available, and no price-only proxy would be faithful.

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
      `python -m pipeline review gap-filling-maturity-timing-greenwood-2010 --match yes` (or `--match no --note "..."`)
