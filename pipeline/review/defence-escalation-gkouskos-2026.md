# Defence Stocks on Conflict Escalation News (`defence-escalation-gkouskos-2026`)

- Outcome: **not_replicable** on 2026-12-27 (AI-generated, unverified)
- Paper: Geopolitical risk and defence equity: Evidence from conflict escalation and resolution (George Gkouskos, George Galanos, Charalampos Agiropoulos, 2026). https://doi.org/10.1016/j.iref.2026.106304
- Found by: openalex (`doi:10.1016/j.iref.2026.106304`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S105905602601419X/pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy depends on knowing, from news, when an armed conflict escalates or is resolved. Daily prices cannot supply that signal, and the abstract gives no event list or objective rule for building one.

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
      `python -m pipeline review defence-escalation-gkouskos-2026 --match yes` (or `--match no --note "..."`)
