# Ramadan Window Long in Indonesia ETF (`ramadan-eido-fnb-arifin-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: The Dynamics of Indonesian Food and Beverage Sector Stocks during Holy Month of Ramadan using Markov Switch Approach (Salahuddin Rijal Arifin, Rizky Atika Salsabila Ivabianca Putri, Vanya Pinkan Maridelana, Elisabeth Fransiska Sibarani, Tria Putri Noviasari, 2026). https://doi.org/10.63922/ijbqr.v4i04.8443
- Found by: openalex (`doi:10.63922/ijbqr.v4i04.8443`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a Ramadan seasonality test on Indonesian food and beverage stocks. A calendar rule that holds the Indonesia ETF during Ramadan can be tested with daily prices. The paper itself finds no significant effect, so this is a test of a null result.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hard-code the Ramadan windows as listed. Weight is 1.0 if the next session is within a window, else 0. EIDO has traded since 2010, so there is enough history. Handle the final window ending in 2026 and extend with approximate dates if needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ramadan-eido-fnb-arifin-2026 --match yes` (or `--match no --note "..."`)
