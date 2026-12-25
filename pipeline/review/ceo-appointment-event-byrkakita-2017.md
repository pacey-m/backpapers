# Short After CEO Appointment Announcements (Warsaw Stock Exchange) (`ceo-appointment-event-byrkakita-2017`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Stock Market Reaction to CEO Appointment – Preliminary Results (Univeristy of Szczecin, Katarzyna Byrka-Kita, Mateusz Czerwiński, Agnieszka Perepeczo, Univeristy of Szczecin, 2017). https://doi.org/10.7206/jmba.ce.2450-7814.194
- Found by: openalex (`doi:10.7206/jmba.ce.2450-7814.194`); text used: abstract only (open-access PDF: HTTP 404 for https://journals.kozminski.edu.pl/system/files/Byrka-Kita_Czerwinski_Pres-Perepeczo_2_2017.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an event study whose signal is the date of each CEO appointment announcement at Warsaw-listed companies. No free daily price series carries those dates, and the Polish stocks are not available in the engine.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract only. It gives a CAAR of -1.566% in the (0,+20) window and no Sharpe ratio.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ceo-appointment-event-byrkakita-2017 --match yes` (or `--match no --note "..."`)
