# Dekansho-bushi: Long Japan in H1, Short in H2 (`dekansho-bushi-japan-sakakibara-2013`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The Calendar Structure of the J apanese Stock Market: The ‘Sell in M ay Effect’ versus the ‘ D ekansho‐bushi Effect’ (Shigeki Sakakibara, Takashi Yamasaki, Katsuhiko Okada, 2013). https://doi.org/10.1111/irfi.12003
- Found by: openalex (`doi:10.1111/irfi.12003`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a clear calendar rule for Japanese stocks: long in January-June, short in July-December. It can be tested with a Japan ETF (EWJ) or Nikkei futures. Details are filled in by assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On each month-end decision date, look at the month number of the following month (current month % 12 + 1). Weight +1 if it is 1-6, else -1. Always fully invested.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dekansho-bushi-japan-sakakibara-2013 --match yes` (or `--match no --note "..."`)
