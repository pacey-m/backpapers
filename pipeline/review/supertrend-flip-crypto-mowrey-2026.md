# Supertrend Flip Long/Short on Major Crypto Pairs (`supertrend-flip-crypto-mowrey-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Signals as a Swarm: Walk-Forward Validation of an Open Chart's Signals with Capability-Weighted Convergence (Adrian Mowrey, 2026). https://doi.org/10.5281/zenodo.25247764
- Found by: openalex (`doi:10.5281/zenodo.25247764`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes chart signals (Supertrend flips and others) evaluated on crypto pairs, and a close-based Supertrend flip rule can be implemented on daily Yahoo crypto closes. The paper's own result is a null one, so this is a low-confidence, abstract-only test of that rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are 1/5 per coin, with sign by Supertrend state. If a coin has insufficient history (fewer than 11 closes), set its weight to 0. The state persists between days, so recompute it from the full window each day. All five coins have history from 2017-11-09 or earlier.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review supertrend-flip-crypto-mowrey-2026 --match yes` (or `--match no --note "..."`)
