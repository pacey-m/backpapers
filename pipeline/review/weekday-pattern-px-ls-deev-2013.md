# Czech PX Day-of-the-Week Pattern on a Polish ETF Proxy (`weekday-pattern-px-ls-deev-2013`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Intraday and intraweek trade anomalies on the Czech stock market (Oleg Deev, Dagmar Linnertová, 2013). https://doi.org/10.11118/actaun201260040079
- Found by: openalex (`doi:10.11118/actaun201260040079`); text used: open-access PDF (http://acta.mendelu.cz/doi/10.11118/actaun201260040079.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's descriptive stats show a day-of-week pattern in Czech PX returns (positive Wed/Thu, negative Tue/Fri) that can be turned into a simple weekday long-short rule. The PX itself is not tradable on free data, so the rule is tested on a Polish ETF proxy. The paper finds no significant effect in the full sample, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight on decision date d = weight for weekday of the session two sessions later (Tue -1, Wed +1, Thu +1, Fri -1, Mon 0), so that the position earns that session's close-to-close return given next-session-close execution. If the engine's convention differs, align so the return earned on a Tuesday or Friday session is short and on a Wednesday or Thursday session is long.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-pattern-px-ls-deev-2013 --match yes` (or `--match no --note "..."`)
