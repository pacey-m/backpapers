# ESG-Based Sustainability Uncertainty Index (ESGUI) (`esgui-uncertainty-index-ongan-2025`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Introducing the New ESG ‐Based Sustainability Uncertainty Index (ESGUI) (Serdar Ongan, İsmet Göçer, Cem Işık, 2025). https://doi.org/10.1002/sd.3351
- Found by: openalex (`doi:10.1002/sd.3351`); text used: open-access PDF (https://strathprints.strath.ac.uk/91863/1/Ongan-etal-SD-2025-Introducing-the-new-ESG-based-Sustainability-Uncertainty-Index.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper builds a text-mining uncertainty index from Economist Intelligence Unit country reports and tests it only against macro variables with a VAR. It gives no trading rule, and the index is not derivable from free daily prices.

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
      `python -m pipeline review esgui-uncertainty-index-ongan-2025 --match yes` (or `--match no --note "..."`)
