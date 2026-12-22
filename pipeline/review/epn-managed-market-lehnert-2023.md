# Environmental Policy Uncertainty-Managed Equity Market (`epn-managed-market-lehnert-2023`)

- Outcome: **not_replicable** on 2026-12-21 (AI-generated, unverified)
- Paper: Environmental policy and equity prices (Thorsten Lehnert, 2023). https://doi.org/10.1371/journal.pone.0289397
- Found by: openalex (`doi:10.1371/journal.pone.0289397`); text used: open-access PDF (https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0289397&type=printable), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy scales market exposure by a monthly newspaper-based environmental policy uncertainty index (EPN), which is published only on FRED and is not carried by any Yahoo ticker. The paper shows EPN has low correlation with VIX and realized volatility, so no price proxy approximates the signal.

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
      `python -m pipeline review epn-managed-market-lehnert-2023 --match yes` (or `--match no --note "..."`)
