# SOXL Daily MA30 Repair-and-Hold Trend Rule (`soxl-ma30-repair-han-2026`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: FHAT Technical Note 094: SOXL Dec 21: Breakout or Pullback at Resistance? (韩英善, 2026). https://doi.org/10.5281/zenodo.25455840
- Found by: openalex (`doi:10.5281/zenodo.25455840`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives only a one-day SOXL scenario plan. Its one rule that can be computed from daily closes is staying long while price holds above the daily MA30 after a multi-session repair, with the MA30 as the defensive line. I implemented that as a simple trend rule and flagged it as low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Needs at least 33 sessions of history. Use adjusted closes. Rolling mean of 30 including today. If the history is insufficient, stay flat. The weight is binary (1.0 or 0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review soxl-ma30-repair-han-2026 --match yes` (or `--match no --note "..."`)
