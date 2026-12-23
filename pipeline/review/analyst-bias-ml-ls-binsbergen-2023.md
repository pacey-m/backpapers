# Short Firms with Upward-Biased Analyst Earnings Forecasts (ML Benchmark) (`analyst-bias-ml-ls-binsbergen-2023`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Man versus Machine Learning: The Term Structure of Earnings Expectations and Conditional Biases (Jules H. van Binsbergen, Xiao Han, Alejandro Lopez-Lira, 2023). https://doi.org/10.1093/rfs/hhac085
- Found by: openalex (`doi:10.1093/rfs/hhac085`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/advance-article-pdf/doi/10.1093/rfs/hhac085/48180810/hhac085.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the gap between analysts' earnings forecasts and a machine-learning earnings forecast built from accounting data. Neither input can be built from free daily prices, so only the description can be listed.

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
      `python -m pipeline review analyst-bias-ml-ls-binsbergen-2023 --match yes` (or `--match no --note "..."`)
