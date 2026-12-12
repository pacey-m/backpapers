# Long-Only Post-Earnings-Announcement Drift in Micro- and Small-Caps (`pead-microsmall-noronha-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: Post-Earnings-Announcement Drift in Micro- and Small-Cap Equities: An Implementation Study with Return Attribution and Capacity Analysis (Rhys Noronha, 2026). https://doi.org/10.2139/ssrn.7683647
- Found by: ssrn (`doi:10.2139/ssrn.7683647`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy needs earnings announcement dates to measure the price reaction to each announcement, and it trades micro- and small-cap US stocks. Neither is available in the engine, which offers only prices and S&P 500 members.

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
      `python -m pipeline review pead-microsmall-noronha-2026 --match yes` (or `--match no --note "..."`)
