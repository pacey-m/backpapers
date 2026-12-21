# Climate Risk Index Predictability of Stock Returns (`climate-risk-index-predictability-adediran-2024`)

- Outcome: **not_replicable** on 2026-12-21 (AI-generated, unverified)
- Paper: Climate Risk and Stock Markets: Implications for Market Efficiency and Return Predictability (Idris A. Adediran, Phebian N. Bewaji, Olajide Omowonuola Oyadeyi, 2024). https://doi.org/10.1080/1540496x.2023.2298251
- Found by: openalex (`doi:10.1080/1540496x.2023.2298251`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The only signal is a daily climate risk index the authors built themselves, presumably from news or text data, and no free price series reproduces it. The abstract also gives no concrete, tradable rule. A price-only proxy would be a different strategy from the paper's.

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
      `python -m pipeline review climate-risk-index-predictability-adediran-2024 --match yes` (or `--match no --note "..."`)
