# Market Timing with Aggregate Net Share Issuance (`aggregate-nsi-timing-chen-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: Aggregate Net Share Issuance and Stock Market Returns: A Time‐Series Analysis (Yinfei Chen, Linda H. Chen, George J. Jiang, Lan Luo, 2026). https://doi.org/10.1111/fire.70094
- Found by: openalex (`doi:10.1111/fire.70094`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is aggregate net share issuance, the market-wide change in split-adjusted shares outstanding. That needs shares-outstanding or market-cap data for all listed firms, and no free daily price series supplies it or a close proxy for it. The paper does describe a tradable market-timing rule, so it is listed for reference.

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
      `python -m pipeline review aggregate-nsi-timing-chen-2026 --match yes` (or `--match no --note "..."`)
