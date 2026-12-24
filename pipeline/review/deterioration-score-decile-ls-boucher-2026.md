# Accounting-Deterioration Score Decile Long-Short (`deterioration-score-decile-ls-boucher-2026`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: The Invisible Balance Sheet: Can Intraday Financial Markets Detect Corporate Deterioration Before Accounting Disclosures? (Simon-Pierre Boucher, 2026). https://doi.org/10.5281/zenodo.23933467
- Found by: openalex (`doi:10.5281/zenodo.23933467`); text used: open-access PDF (https://zenodo.org/records/23933468/files/wp39_uqo.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The only tradable element is a monthly decile long-short sort on a machine-learned deterioration score. That score needs point-in-time quarterly accounting data and a gradient-boosted model trained on fundamentals plus 1-minute and daily volume features across thousands of firms, which free daily closes cannot supply. The paper also finds the strategy has no positive value.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: -0.44, annual return: None, annual vol: None
- Where: Table 10, LB5 (1-minute score) gross: long-short Sharpe -0.44, mean L/S -0.65%/month, FF5+MOM alpha -0.59%/month (t=-1.85), 2016-2026.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review deterioration-score-decile-ls-boucher-2026 --match yes` (or `--match no --note "..."`)
