# Defense-Sector Abnormal Shock Persistence (Armed-Conflict Proxy) (`conflict-shock-defense-persistence-benameur-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A Shock to Remember: Dynamic Stock-Market Responses to Armed Conflict (Kameleddine B. Benameur, Yaacob Ibrahim, Jamal Ali Al‐Khasawneh, Ahmed Hassanein, 2026). https://doi.org/10.3390/ijfs14110302
- Found by: openalex (`doi:10.3390/ijfs14110302`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is an event study of sector abnormal-return trajectories after armed-conflict announcements, with no explicit trading rule. A price-only proxy is testable: detect an abnormal defence-sector shock, then trade the paper's majority 'persistent amplification' pattern. Only the abstract was available, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 256 sessions of history before the first signal. Track entry date per position and count sessions held; exit when held >= 20 sessions. Return 'no change' while holding. If ITA or SPY lacks data, stay flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review conflict-shock-defense-persistence-benameur-2026 --match yes` (or `--match no --note "..."`)
