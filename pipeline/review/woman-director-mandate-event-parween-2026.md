# India Independent Woman Director Mandate: Bound vs Compliant Firms (`woman-director-mandate-event-parween-2026`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Did investors price India’s independent woman director mandate? Announcement returns under event-date clustering (Neha Parween, Vineeta Kumari, 2026). https://doi.org/10.63637/ija.v58i2.10
- Found by: openalex (`doi:10.63637/ija.v58i2.10`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is a one-off 2017-2018 regulatory announcement, split by board data on whether a firm had an independent woman director. That board data is not available as free daily prices, and the event dates fall at the start of the out-of-sample window, so there is nothing to trade or test repeatedly.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review woman-director-mandate-event-parween-2026 --match yes` (or `--match no --note "..."`)
