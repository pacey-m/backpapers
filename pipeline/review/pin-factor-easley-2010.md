# PIN Factor: Long High-PIN, Short Low-PIN Stocks (Size-Neutral) (`pin-factor-easley-2010`)

- Outcome: **not_replicable** on 2026-12-21 (AI-generated, unverified)
- Paper: Factoring Information into Returns (David A. Easley, Soeren Hvidkjaer, Maureen O’Hara, 2010). https://doi.org/10.1017/s0022109010000074
- Found by: openalex (`doi:10.1017/s0022109010000074`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is PIN, a probability of informed trading estimated by maximum likelihood from daily counts of buyer- and seller-initiated trades, which come from tick-level trade and quote data. No free daily price series can supply it, even approximately.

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
      `python -m pipeline review pin-factor-easley-2010 --match yes` (or `--match no --note "..."`)
