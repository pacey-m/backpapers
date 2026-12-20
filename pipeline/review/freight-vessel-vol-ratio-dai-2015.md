# Dry Bulk Freight and Vessel Price Volatility Transmission Ratio (`freight-vessel-vol-ratio-dai-2015`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: An empirical analysis of freight rate and vessel price volatility transmission in global dry bulk shipping market (Lei Dai, Hao Hu, Di Zhang, 2015). https://doi.org/10.1016/j.jtte.2015.08.007
- Found by: openalex (`doi:10.1016/j.jtte.2015.08.007`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy depends on dry bulk freight rate series and newbuilding and secondhand vessel price series. Free daily Yahoo closes do not provide these. The abstract also gives no precise trading rule, only a 'simple ratio' for allocation guidance.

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
      `python -m pipeline review freight-vessel-vol-ratio-dai-2015 --match yes` (or `--match no --note "..."`)
