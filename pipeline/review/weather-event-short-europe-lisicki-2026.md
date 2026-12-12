# Short European Equity Indices After Extreme Weather Events (`weather-event-short-europe-lisicki-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: Impact of the Weather-Related Events on the Investors’ Behavior: Event Study of European Stock Markets during the Times of Increased Market Uncertainty (Bartłomiej Lisicki, Monika Wieczorek‐Kosmala, Huseyn Guliyev, 2026). https://doi.org/10.18778/1508-2008.29.32
- Found by: openalex (`doi:10.18778/1508-2008.29.32`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper implies a tradable event rule: underweight or short a European country's equity index after an extreme weather event, especially a flood. Its signal, though, is the dates and locations of those events, which come from a disaster database and cannot be derived from free daily prices.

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
      `python -m pipeline review weather-event-short-europe-lisicki-2026 --match yes` (or `--match no --note "..."`)
