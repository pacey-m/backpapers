# Hedge Fund Selection with Liquidity-Risk-Adjusted Alpha Predictability (`hf-liquidity-alpha-selection-gibsonbrandon-2013`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Liquidity Risk, Return Predictability, and Hedge Funds’ Performance: An Empirical Study (Rajna Gibson Brandon, Songtao Wang, 2013). https://doi.org/10.1017/s0022109012000634
- Found by: openalex (`doi:10.1017/s0022109012000634`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's strategy ranks individual hedge funds by predicted alpha and then adjusts for liquidity risk. That needs hedge fund return databases and the Pastor-Stambaugh liquidity factor, which is built from stock volume. No free daily price series can supply either, even approximately.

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
      `python -m pipeline review hf-liquidity-alpha-selection-gibsonbrandon-2013 --match yes` (or `--match no --note "..."`)
