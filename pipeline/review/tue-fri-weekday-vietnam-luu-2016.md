# Vietnam Tuesday-to-Friday Weekday Seasonality (`tue-fri-weekday-vietnam-luu-2016`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Seasonality Effect on the Vietnamese Stock Exchange (Chung Tien Luu, Cuong Hung Pham, Long Pham, 2016). https://doi.org/10.5430/ijfr.v7n3p28
- Found by: openalex (`doi:10.5430/ijfr.v7n3p28`); text used: open-access PDF (https://www.sciedupress.com/journal/index.php/ijfr/article/download/9547/5785), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's day-of-the-week finding (Tuesday weakest, Friday strongest on the VN-Index) gives a simple calendar rule. It can be tested with the US-listed Vietnam ETF VNM using daily closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are 1.0 on Mon/Tue/Wed decision dates and 0.0 on Thu/Fri decision dates, subject to the holiday adjustment in the rules. Implement this by checking whether the next session is a Friday: if it is, set the weight to 0.0 on the current decision; otherwise 1.0 if the current weekday is Mon/Tue/Wed, else 0.0. Start flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tue-fri-weekday-vietnam-luu-2016 --match yes` (or `--match no --note "..."`)
