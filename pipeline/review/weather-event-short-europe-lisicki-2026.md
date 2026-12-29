# European Stock Index Reaction to Extreme Weather Events (`weather-event-short-europe-lisicki-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Impact of the Weather-Related Events on the Investors’ Behavior: Event Study of European Stock Markets during the Times of Increased Market Uncertainty (Bartłomiej Lisicki, Monika Wieczorek‐Kosmala, Huseyn Guliyev, 2026). https://doi.org/10.18778/1508-2008.29.32
- Found by: openalex (`doi:10.18778/1508-2008.29.32`); text used: full text (https://czasopisma.uni.lodz.pl/CER/article/download/31684/30567), read in memory, references and proofs removed (11,007 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The only signal is the occurrence of a storm, flood, wildfire or mass movement in a given country, taken from the EM-DAT disaster database and hand-filtered by the authors, and price data cannot reveal it. The paper is an event study that measures market reactions and does not itself define a trading rule.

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
      `python -m pipeline review weather-event-short-europe-lisicki-2026 --match yes` (or `--match no --note "..."`)
