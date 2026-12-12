# Greedy SDF-Approximating Factor Model (Tangency of Selected Pricing Factors) (`greedy-sdf-factor-tangency-tien-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: A Pricing Model for the Factor Zoo (Hsianghung Tien, 2026). https://doi.org/10.2139/ssrn.7775980
- Found by: ssrn (`doi:10.2139/ssrn.7775980`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The tradable output is a maximum-Sharpe (tangency) combination of up to seven factors, chosen greedily from 148 published characteristic-based long-short factors. Most of those factors need accounting and other firm-level data from the full US cross-section, which free daily prices cannot provide.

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
      `python -m pipeline review greedy-sdf-factor-tangency-tien-2026 --match yes` (or `--match no --note "..."`)
