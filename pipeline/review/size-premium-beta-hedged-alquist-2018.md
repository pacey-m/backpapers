# Beta-Hedged Small-Minus-Large Size Spread (`size-premium-beta-hedged-alquist-2018`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Fact, Fiction, and the Size Effect (Ron Alquist, Ronen Israel, Tobias J. Moskowitz, 2018). https://doi.org/10.3905/jpm.2018.1.082
- Found by: openalex (`doi:10.3905/jpm.2018.1.082`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's subject is the size effect, which can be tested as a small-cap minus large-cap spread with free ETF prices. Only the abstract is available, so the details are our own assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily returns from the adjusted closes. If fewer than 252 sessions of history exist, hold no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review size-premium-beta-hedged-alquist-2018 --match yes` (or `--match no --note "..."`)
