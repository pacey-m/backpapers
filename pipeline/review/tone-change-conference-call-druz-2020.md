# Managerial Tone Change in Conference Calls Long-Short (`tone-change-conference-call-druz-2020`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: When Managers Change Their Tone, Analysts and Investors Change Their Tune (Marina Druz, Ivan Petzev, Alexander F. Wagner, Richard Zeckhauser, 2020). https://doi.org/10.1080/0015198x.2019.1707592
- Found by: openalex (`doi:10.1080/0015198x.2019.1707592`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the change in negative-word share in earnings conference call transcripts, which needs text data that no free daily price series provides, even approximately.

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
      `python -m pipeline review tone-change-conference-call-druz-2020 --match yes` (or `--match no --note "..."`)
