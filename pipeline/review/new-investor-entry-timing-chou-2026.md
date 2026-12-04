# Market Timing with New Investor Account Openings (`new-investor-entry-timing-chou-2026`)

- Outcome: **not_replicable** on 2026-12-04 (AI-generated, unverified)
- Paper: New investors and market return predictability (Robin K. Chou, Yun-Feng Kan, Kuan‐Cheng Ko, Wen-Chi Lo, 2026). https://doi.org/10.1080/13504851.2026.2771521
- Found by: openalex (`doi:10.1080/13504851.2026.2771521`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The predictor is the monthly ratio of new brokerage account openings to total accounts on the Shanghai Stock Exchange. That is administrative investor data, which no free daily price series can supply or reasonably approximate. The paper does describe a tradable market-timing idea, so it is listed for reference.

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
      `python -m pipeline review new-investor-entry-timing-chou-2026 --match yes` (or `--match no --note "..."`)
