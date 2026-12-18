# Payment-Stock Headline Gain Fade (`payments-headline-fade-pradhan-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Protocol Design and the Re-pricing of Payment Firms: Heterogeneous Evidence from Six Agentic-commerce Announcements (Sourabh Pradhan, 2026). https://doi.org/10.2139/ssrn.7774598
- Found by: ssrn (`doi:10.2139/ssrn.7774598`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The event dates cannot be reproduced from prices. The abstract does report one pattern that can: the payments sector rises on the headline day and gives the gain back over the next sessions. I test that as a rule that fades large abnormal up-days in a payments basket, hedged with SPY. This is a loose proxy. The FI ticker has no Yahoo data, so I removed it from the basket.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Entry signal is computed from closes up to the decision date, and the trade fills at the next close per the engine. If the history is under 60 sessions, do nothing. Ignore NaN stocks in the basket and reweight to the available names, with the short 0.5 split equally.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review payments-headline-fade-pradhan-2026 --match yes` (or `--match no --note "..."`)
