# Fiscal Capex Credibility Long-Short in Indian Infrastructure Stocks (`capex-credibility-india-infra-harikatha-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: Capex Promises and Execution Risk: Asset Pricing Implications of Fiscal Credibility in India's Infrastructure Sector (Naga Sai Niharika Harikatha, 2026). https://doi.org/10.2139/ssrn.7733443
- Found by: ssrn (`doi:10.2139/ssrn.7733443`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy is a tradable long-short portfolio, but its signal is a ministry-level execution-credibility score built from Indian Union Budget data (announced versus actual capital expenditure by ministry), plus a mapping of each firm to its ministry. No price series carries either, even approximately.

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
      `python -m pipeline review capex-credibility-india-infra-harikatha-2026 --match yes` (or `--match no --note "..."`)
