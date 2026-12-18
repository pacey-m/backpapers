# Tokenized Gold Weekend Move Fade (`tokenized-gold-weekend-fade-japlani-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: When the Gold Market Sleeps: Weekend Price Signals from Tokenized Gold (Ardiansyah Japlani, Ernie Hendrawaty, Igo Febrianto, 2026). https://doi.org/10.47743/saeb-2026-0045
- Found by: openalex (`doi:10.47743/saeb-2026-0045`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a tradable idea: the weekend token return carries only a small signal share (coefficient about 0.2 to 0.4) and the rest is noise. A daily-price version can fade the weekend move in PAXG-USD, though only as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Crypto calendar: identify Sundays via the session date (UTC). The Friday close is the session two days before Sunday. If PAXG has no data for those days, stay flat. The Monday decision always returns 0 (flat), unless the Monday itself is a Sunday setup, which cannot happen.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tokenized-gold-weekend-fade-japlani-2026 --match yes` (or `--match no --note "..."`)
