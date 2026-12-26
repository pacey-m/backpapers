# Bollinger Band Reversal on EUR/USD (`bollinger-reversal-kolkova-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Binary Options As A Modern Fenomenon Of Financial Business (Andrea Kolková, Lucie Lenertová, 2016). https://doi.org/10.37335/ijek.v4i1.37
- Found by: openalex (`doi:10.37335/ijek.v4i1.37`); text used: open-access PDF (https://ijek.org/index.php/IJEK/article/download/37/34), read in memory, references and proofs removed (2,500 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core signal, fading a close outside the Bollinger bands on EUR/USD, can be computed from daily rates. The paper's 5-minute bars and 15-minute binary options are not available, so this is a loose daily analogue.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use a rolling 20-close window with ddof=0. Do nothing until 20 closes exist. The engine's entry date is the fill date (t+1): while a position is open, return 'no change' until 2 sessions have passed since the entry date, then return weight 0 (that decision is session t+3 and fills at t+4). If an entry order has been issued but the engine does not yet show the position, do not issue a conflicting one. On other flat days with no signal, return 'no change' or zero weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bollinger-reversal-kolkova-2016 --match yes` (or `--match no --note "..."`)
