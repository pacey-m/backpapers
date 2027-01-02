# Mexican Peso Futures 0.5% Filter Rule (`peso-filter-cabrero-2013`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Eficiencia en el Mercado Accionario: Nueva Evidencia para el Caso Mexicano (Fausto Hernández Trillo, Rodolfo Cermeño, Rodrigo Cabrero, Banorte, 2013). https://doi.org/10.21919/remef.v8i1.41
- Found by: openalex (`doi:10.21919/remef.v8i1.41`); text used: full text (https://www.remef.org.mx/index.php/remef/article/download/41/67), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines filter and moving-average trading rules on Mexican peso futures and reports what they earned, and the engine has the CME peso future (6M=F). The first rule it defines in full, the 0.5% filter, can be copied directly.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0345, annual vol: None
- Where: Section 3.4 (Discusión), p. 68: annualised return of the 0.5% filter rule on the observed peso futures series, 1997-2011, before transaction costs (2.35% with an assumed 2 bp per trade). No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.3, p. 59)
- Rule 2: found in the paper (Section 2.3, p. 60); our own choice: Measuring the first trough from the start of the price history, and counting an exact 0.5% move as a signal.
- Rule 3: found in the paper (Section 2.3, p. 61)
- Rule 4: found in the paper (Section 2.3, p. 61 (filter sizes, first is 0.5%))
- Rule 5: found in the paper (Section 2.3, p. 61); our own choice: Position size of 100% of NAV notional.

## Notes from extraction to coding
The position is path-dependent: on each decision date, replay the state machine over the whole 6M=F close history available up to that date (expanding window, skipping NaNs), starting flat with trough = first close. Update the running peak or trough with today's close before testing the threshold; a new extreme cannot trigger a reversal on the same day. At most one state change per session. Return the current state as the target weight every day. Back-adjusted price levels are only used through ratios.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review peso-filter-cabrero-2013 --match yes` (or `--match no --note "..."`)
