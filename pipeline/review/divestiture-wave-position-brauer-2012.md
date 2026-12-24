# Industry Divestiture Wave Position Event Strategy (`divestiture-wave-position-brauer-2012`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Industry Divestiture Waves: How a Firm's Position Influences Investor Returns (Matthias F. Brauer, Margarethe F. Wiersema, 2012). https://doi.org/10.5465/amj.2010.1099
- Found by: openalex (`doi:10.5465/amj.2010.1099`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an event study of stock returns around corporate divestiture announcements, conditioned on a firm's position within an industry divestiture wave. That needs a database of divestiture announcements by firm and date, which free daily prices cannot supply.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review divestiture-wave-position-brauer-2012 --match yes` (or `--match no --note "..."`)
