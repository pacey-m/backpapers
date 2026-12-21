# Ramadan Effect in Saudi Arabian Equities (KSA ETF) (`ramadan-saudi-etf-wasiuzzaman-2017`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Mood, religious experience and the Ramadan effect (Shaista Wasiuzzaman, Noura Abdullah Al-Musehel, 2017). https://doi.org/10.1108/ijoem-01-2017-0001
- Found by: openalex (`doi:10.1108/ijoem-01-2017-0001`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a calendar effect (higher Saudi stock returns during Ramadan) that can be tested with a US-listed Saudi Arabia ETF and a hard-coded Ramadan calendar. The Iranian market is not available, so only the Saudi leg is implemented.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hard-code the Ramadan windows. KSA has prices only from about 2015-09, so the 2015 window is irrelevant. Weight is 1.0 on dates inside a window, else 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ramadan-saudi-etf-wasiuzzaman-2017 --match yes` (or `--match no --note "..."`)
