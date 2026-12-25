# Availability Heuristic and Reactions to Analyst Recommendation Revisions (`availability-heuristic-revisions-kliger-2010`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: The Availability Heuristic and Investors' Reaction to Company-Specific Events (Doron Kliger, Andrey Kudryavtsev, 2010). https://doi.org/10.1080/15427561003591116
- Found by: openalex (`doi:10.1080/15427561003591116`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is an analyst recommendation upgrade or downgrade, which no free daily price series provides. The paper is an event study, but a trading rule can be read from it. Because analyst revisions are unavailable, it cannot be tested.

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
      `python -m pipeline review availability-heuristic-revisions-kliger-2010 --match yes` (or `--match no --note "..."`)
