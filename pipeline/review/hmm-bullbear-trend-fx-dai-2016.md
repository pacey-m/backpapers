# Hidden Bull-Bear Filter Trend Following on G10 Currencies (`hmm-bullbear-trend-fx-dai-2016`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Optimal Trend Following Trading Rules (Min Dai, Zhou Yang, Qi Zhang, Qiji Jim Zhu, 2016). https://doi.org/10.1287/moor.2015.0743
- Found by: openalex (`doi:10.1287/moor.2015.0743`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a hidden-Markov bull/bear model whose optimal rule is trend following based on the posterior bull probability. That can be implemented from daily prices with a Wonham-type filter, so we apply it to G10 currency pairs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the filter from scratch on each decision date over the available window (up to 700 sessions). Hold p at 0.5 until at least 260 returns are available (weight 0). Work in log-likelihood space or use a ratio form to avoid underflow.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hmm-bullbear-trend-fx-dai-2016 --match yes` (or `--match no --note "..."`)
