# National Stock Indices Around FIFA World Cup Matches (`worldcup-match-effect-lisicki-2026`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Sport anomalies on the worldwide financial markets during the FIFA World Cups (Bartłomiej Lisicki, 2026). https://doi.org/10.60026/ijpamed.v11i2.289
- Found by: openalex (`doi:10.60026/ijpamed.v11i2.289`); text used: full text (https://www.ijpamed.eu/index.php/journal/article/download/289/235), read in memory, references and proofs removed (8,430 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper is an event study whose only tradable signal is which national team played a FIFA World Cup match on which day. That match calendar is not in our price data and the paper does not list it.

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
      `python -m pipeline review worldcup-match-effect-lisicki-2026 --match yes` (or `--match no --note "..."`)
