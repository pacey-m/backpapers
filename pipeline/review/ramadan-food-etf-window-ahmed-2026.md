# Ramadan Window in a Food and Beverage ETF (`ramadan-food-etf-window-ahmed-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Ramadan effect on food stock returns and volatility: Evidence from the Bangladesh stock market (Nafees Ahmed, 2026). https://doi.org/10.18559/ref.2026.2.4209
- Found by: openalex (`doi:10.18559/ref.2026.2.4209`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Bangladeshi food stocks are not available, but the Ramadan calendar window can be applied to a US-listed food and beverage ETF as a loose proxy using only daily closes. This is a weak test of a volatility effect, and it is built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compare each decision date against the hard-coded inclusive date ranges. Weight is 1.0 inside a range, else 0. Trades fill at the next close, so entries and exits lag the signal by one session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ramadan-food-etf-window-ahmed-2026 --match yes` (or `--match no --note "..."`)
