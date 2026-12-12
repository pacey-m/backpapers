# Copying Disclosed Congressional Stock Purchases (`congress-copy-buy-vaughan-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: Copying Congress after disclosure: a pre-specified event study of congressional purchases, 2020-2025 (Olayinka Vaughan, 2026). https://doi.org/10.5281/zenodo.24185823
- Found by: openalex (`doi:10.5281/zenodo.24185823`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper tests a tradable copy-Congress strategy, but its signal is the list of disclosed congressional stock purchases and their disclosure dates. No free daily price series carries that data, so the strategy cannot be rebuilt from prices.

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
      `python -m pipeline review congress-copy-buy-vaughan-2026 --match yes` (or `--match no --note "..."`)
