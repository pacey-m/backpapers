# Long-Term Returns After Hedge Fund Activist Interventions (`activist-longterm-dehaan-2019`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: Long-Term Economic Consequences of Hedge Fund Activist Interventions (Ed deHaan, David F. Larcker, Charles G. McClure, 2019). https://doi.org/10.1007/s11142-019-9480-8
- Found by: openalex (`doi:10.1007/s11142-019-9480-8`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The tradable idea is to buy the targets of hedge fund activist campaigns and hold them long term, but identifying those events needs regulatory filings or a curated activism database. No daily price series carries this information, even approximately.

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
      `python -m pipeline review activist-longterm-dehaan-2019 --match yes` (or `--match no --note "..."`)
