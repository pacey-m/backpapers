# Alliance Partner Return Lead-Lag Long-Short (`alliance-partner-leadlag-cao-2016`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Alliances and Return Predictability (Jie Cao, Tarun Chordia, Chen Lin, 2016). https://doi.org/10.1017/s0022109016000600
- Found by: openalex (`doi:10.1017/s0022109016000600`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the lagged return of each firm's strategic alliance partners, which requires a database of alliance links (SDC Platinum). No free price series provides who partners with whom, so the strategy cannot be approximated from prices.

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
      `python -m pipeline review alliance-partner-leadlag-cao-2016 --match yes` (or `--match no --note "..."`)
