# Weekday Long-Short in Euro Country ETFs (Monday Long, Friday Short) (`weekday-ls-euro-country-etfs-rossi-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Efficient Market Hypothesis And Stock Market Anomalies: Empirical Evidence In Four European Countries (Matteo Rossi, Ardi Gunardi, 2018). https://doi.org/10.19030/jabr.v34i1.10111
- Found by: openalex (`doi:10.19030/jabr.v34i1.10111#weekday-long-short-in-euro-country-etfs`); text used: abstract only (open-access PDF unreadable or too short)
- One of several strategies in this paper: Weekday long-short in euro country ETFs: Equal-weight EWQ, EWG, EWI and EWP basket: long on Monday-closing decision days and short on Friday-closing decision days (hold one session each), flat otherwise. Rebalance daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes weekday calendar anomalies in the French, German, Italian and Spanish stock markets. These can be tested with the country ETFs EWQ, EWG, EWI and EWP using a daily long/short weekday rule, which is distinct from the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the weekday of the decision date. Mon -> +0.25 each, Fri -> -0.25 each, Tue/Wed/Thu -> all zeros (explicitly flat, not 'no change'). The engine handles the next-close execution lag.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-ls-euro-country-etfs-rossi-2018 --match yes` (or `--match no --note "..."`)
