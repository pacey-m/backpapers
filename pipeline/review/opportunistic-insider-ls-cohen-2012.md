# Opportunistic Insider Trading Long-Short (`opportunistic-insider-ls-cohen-2012`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Decoding Inside Information (Lauren H. Cohen, Christopher J. Malloy, Łukasz Pomorski, 2012). https://doi.org/10.1111/j.1540-6261.2012.01740.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2012.01740.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal depends on individual insiders' Form 4 transaction histories (who traded, in which calendar months, in each of the past three years). No free daily price series can supply or approximate that.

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
      `python -m pipeline review opportunistic-insider-ls-cohen-2012 --match yes` (or `--match no --note "..."`)
