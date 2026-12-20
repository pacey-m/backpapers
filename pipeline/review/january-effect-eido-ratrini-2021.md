# January Effect in Indonesian Large Caps (EIDO) (`january-effect-eido-ratrini-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: January Effect di Indonesia Periode 2017 – 2019 (Gusti Ayu Ratrini, I Wayan Suartana, 2021). https://doi.org/10.24843/eja.2021.v31.i03.p18
- Found by: openalex (`doi:10.24843/eja.2021.v31.i03.p18`); text used: open-access PDF (https://ojs.unud.ac.id/index.php/akuntansi/article/download/65444/38884), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper shows January returns on Indonesian large caps exceed other months, which can be traded as a calendar rule on the iShares MSCI Indonesia ETF (EIDO) using daily closes. The Investor33 stocks and index are not available, so EIDO is a proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
EIDO trades since 2010, so full history is available. At month-end decisions, target weight is 1.0 if the decision date's month is December, else 0. Execution is at the next session's close per the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-eido-ratrini-2021 --match yes` (or `--match no --note "..."`)
