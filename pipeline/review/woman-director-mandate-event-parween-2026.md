# India's Independent Woman Director Mandate: Bound minus Compliant Firms around Two Announcements (`woman-director-mandate-event-parween-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Did investors price India’s independent woman director mandate? Announcement returns under event-date clustering (Neha Parween, Vineeta Kumari, 2026). https://doi.org/10.63637/ija.v58i2.10
- Found by: openalex (`doi:10.63637/ija.v58i2.10`); text used: full text (https://ijaiaa.org.in/index.php/ija/article/download/97/90), read in memory, references and proofs removed (4,550 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's long-short comparison of Indian firms needs director-level board records and daily prices of NIFTY 500 stocks, and our data holds neither. It is also an event study of two one-off announcements, not a repeatable rule.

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
      `python -m pipeline review woman-director-mandate-event-parween-2026 --match yes` (or `--match no --note "..."`)
