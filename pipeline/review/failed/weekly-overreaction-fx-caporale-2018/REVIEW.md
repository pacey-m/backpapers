# Weekly Range Overreaction Contrarian on G10 FX Pairs (`weekly-overreaction-fx-caporale-2018`)

- Outcome: **failed** on 2026-12-20 (AI-generated, unverified)
- Paper: Long-term price overreactions: are markets inefficient? (Guglielmo Maria Caporale, Luis A. Gil‐Alana, Alex Plastun, 2018). https://doi.org/10.1007/s12197-018-9464-8
- Found by: openalex (`doi:10.1007/s12197-018-9464-8`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s12197-018-9464-8.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The weekly overreaction-then-counter-move rule can be approximated from daily closes on G10 currency pairs, so it can be tested out of sample, with the paper's high/low range and take-profit target replaced by close-based versions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports per-pair annual returns on a 1:100 margin account (Table 12, e.g. GBPCHF 26.6%, GBPJPY 25.3%, USDJPY 11.9%) and no Sharpe ratio, so none are entered.

## Notes from extraction to coding
Weeks are groups of weekday sessions ending on the last session of each calendar week. Require 31 full weeks of history before signalling. Use the standard deviation with ddof=0 on the 30 weeks before the current week. Gross exposure never exceeds 2.0 (10 pairs x 0.2).

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekly-overreaction-fx-caporale-2018 --match yes` (or `--match no --note "..."`)
