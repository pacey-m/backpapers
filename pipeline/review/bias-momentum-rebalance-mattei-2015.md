# Momentum-Biased Annual Rebalancing of Eight Asset Classes (`bias-momentum-rebalance-mattei-2015`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Analysis of fixed and biased asset allocation rebalancing strategies (Michael D. Mattei, Nicholas Mattei, 2015). https://doi.org/10.1108/mf-10-2015-0264
- Found by: openalex (`doi:10.1108/mf-10-2015-0264`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a bias-factor rebalancing that tilts weights toward recent winners across eight asset classes, which can be implemented with ETF daily closes. Details are filled in with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes: use the last session of each month; 12 months back means the close 12 month-ends earlier. Hold all cash if no ETF has a positive return. No weights if history is insufficient.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bias-momentum-rebalance-mattei-2015 --match yes` (or `--match no --note "..."`)
