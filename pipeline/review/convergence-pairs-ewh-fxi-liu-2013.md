# Cointegrated Convergence Trade on Hong Kong vs China ETFs (`convergence-pairs-ewh-fxi-liu-2013`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Optimal Convergence Trade Strategies (Jun Liu, Allan Timmermann, 2013). https://doi.org/10.1093/rfs/hhs130
- Found by: openalex (`doi:10.1093/rfs/hhs130`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a cointegration-based convergence (pairs) trade that can be tested on a pair of related ETFs using daily closes. The paper's own Hong Kong versus mainland China bank-share pairs are not available, so I use a proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep entry date and entry weights in position state. A negative hedge ratio b is unlikely; use abs(b) and, if b <= 0, skip entry. Use at least 300 sessions before the first signal. All weights are zero when flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review convergence-pairs-ewh-fxi-liu-2013 --match yes` (or `--match no --note "..."`)
