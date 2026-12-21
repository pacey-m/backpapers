# MILA Herding-State Basket Continuation (`herding-dispersion-mila-vieito-2023`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Herding behavior in integrated financial markets: the case of MILA (João Paulo Vieito, Christian Espinosa‐Méndez, Wing‐Keung Wong, Munkh-Ulzii Batmunkh, Enkhbayar Choijil, Mustafa Hussein Abd-Allah, 2023). https://doi.org/10.1108/ijoem-08-2021-1202
- Found by: openalex (`doi:10.1108/ijoem-08-2021-1202`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a herding study, not a trading paper, but a herding signal (low cross-sectional return dispersion) can be turned into a testable continuation rule on country ETFs. This is implemented from the abstract only, so confidence is low. GXG has no Yahoo price data, so Colombia is dropped and the rule uses the three remaining MILA country ETFs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
No signal until 250 sessions of CSAD20 history exist; hold cash until then. Use the previous 250 values of CSAD20, excluding today's value, for the median.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review herding-dispersion-mila-vieito-2023 --match yes` (or `--match no --note "..."`)
