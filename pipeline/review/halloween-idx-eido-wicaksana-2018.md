# Halloween Effect on Indonesian Equities (EIDO) (`halloween-idx-eido-wicaksana-2018`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Halloween Effect in Indonesia Stock Exchange (Satria Bagus Wicaksana, Nadia Asandimitra, 2018). https://doi.org/10.6007/ijarafms/v8-i3/4545
- Found by: openalex (`doi:10.6007/ijarafms/v8-i3/4545`); text used: open-access PDF (https://hrmars.com/papers_submitted/4545/Halloween_Effect_in_Indonesia_Stock_Exchange.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper tests the Halloween (Nov-Apr vs May-Oct) seasonal on the Jakarta Composite Index. It can be traded as a calendar rule on the Indonesia ETF EIDO using daily closes, and the position is out of the market about half the time.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision on the last session of each calendar month: weight 1.0 if the month is Oct, Nov, Dec, Jan, Feb or Mar; otherwise 0.0. EIDO has traded since mid-2010, so there is no history problem.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review halloween-idx-eido-wicaksana-2018 --match yes` (or `--match no --note "..."`)
