# Mutual Fund Attention Allocation Across the Business Cycle (`attention-allocation-funds-kacperczyk-2016`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: A Rational Theory of Mutual Funds' Attention Allocation (Marcin T. Kacperczyk, Stijn Van Nieuwerburgh, Laura Veldkamp, 2016). https://doi.org/10.3982/ecta11412
- Found by: openalex (`doi:10.3982/ecta11412`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an attention-allocation model tested on mutual fund holdings and returns. Its tradable content (funds' portfolio covariance with payoff shocks and fund-level excess returns by business-cycle state) needs fund holdings data, which free daily prices cannot supply. Only the abstract was available, and the related business-cycle timing idea is already in the library.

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
      `python -m pipeline review attention-allocation-funds-kacperczyk-2016 --match yes` (or `--match no --note "..."`)
