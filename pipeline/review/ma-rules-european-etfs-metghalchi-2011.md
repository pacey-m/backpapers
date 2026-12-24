# Moving Average Rules on European Country ETFs (`ma-rules-european-etfs-metghalchi-2011`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Are moving average trading rules profitable? Evidence from the European stock markets (Massoud Metghalchi, Juri Marcucci, Yung-Ho Chang, 2011). https://doi.org/10.1080/00036846.2010.543084
- Found by: openalex (`doi:10.1080/00036846.2010.543084`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes moving-average trading rules on European stock markets. Country ETFs and the S&P 500 are not European, so the rule is implemented on European country ETFs with a standard 1-200 variable moving average, long or flat.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The instruments list as written has EWL twice, which is an error: use the unique list EWU, EWG, EWQ, EWP, EWI, EWL, EWN, EWD, EWK, EWO. Keep a 10% slice per ETF. Skip an ETF whose 200-day history is incomplete (zero weight).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-rules-european-etfs-metghalchi-2011 --match yes` (or `--match no --note "..."`)
