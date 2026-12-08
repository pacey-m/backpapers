# Equal Risk Contribution Portfolio of US Sector ETFs (240-day window) (`erc-sectors-pastorino-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Risk Budget Allocation: Does the Risk Metric Matter? (Caterina Pastorino, Pierpaolo Uberti, 2026). https://arxiv.org/abs/2612.08778
- Found by: arxiv (`arxiv:2612.08778`); text used: arXiv HTML (https://arxiv.org/html/2612.08778)
- Model: claude-opus-5-5
- Decision: replicate. The paper studies risk-parity (equal risk contribution) allocations under several risk measures, estimated on a rolling window of daily returns over 10 US sector portfolios, and finds the risk measure barely matters. The long-only ERC portfolio on sector ETFs can be computed from daily closes alone. We implement the standard-deviation version, which the paper finds statistically indistinguishable out of sample from the tail-risk versions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Before the first date with 241 valid closes for all nine ETFs, return no position (or wait). If V has a non-positive diagonal entry, skip the update and keep the previous weights. Use the population or sample covariance consistently; the scaling does not change the normalised weights. Results must be deterministic, with no randomness in initialisation.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review erc-sectors-pastorino-2026 --match yes` (or `--match no --note "..."`)
