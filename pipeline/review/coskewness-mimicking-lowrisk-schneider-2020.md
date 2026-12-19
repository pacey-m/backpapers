# Coskewness Factor-Mimicking Portfolios from Option-Implied Skewness (`coskewness-mimicking-lowrisk-schneider-2020`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: Low‐Risk Anomalies? (Paul Georg Schneider, Christian Wagner, Josef Zechner, 2020). https://doi.org/10.1111/jofi.12910
- Found by: openalex (`doi:10.1111/jofi.12910`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jofi.12910)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is option-implied ex ante skewness, used to build coskewness factor-mimicking portfolios, and no free daily price series provides it. The betting-against-beta and betting-against-volatility strategies it studies are already in the library as separate entries.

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
      `python -m pipeline review coskewness-mimicking-lowrisk-schneider-2020 --match yes` (or `--match no --note "..."`)
