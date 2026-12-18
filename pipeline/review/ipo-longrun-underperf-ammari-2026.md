# Long-run IPO Underperformance: Short IPO ETF vs Market (`ipo-longrun-underperf-ammari-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Sous-évaluation initiale et performance à long terme des introductions en bourse : cas de la Bourse de Casablanca (Zaynab Ammari, Siraj EL AAROUBI, 2026). https://doi.org/10.5281/zenodo.24826067
- Found by: openalex (`doi:10.5281/zenodo.24826067`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's tradable idea is that newly listed shares underperform the market over the long run. Casablanca stocks and the MASI index are not on Yahoo, so I test the idea on US IPOs with a loose proxy: short the Renaissance IPO ETF against SPY.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Constant weights of -0.5 IPO and +0.5 SPY, recomputed at each month-end. The IPO ETF has traded since 2013, so there is full history for the backtest.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ipo-longrun-underperf-ammari-2026 --match yes` (or `--match no --note "..."`)
