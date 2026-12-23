# Scaled Cross-Sectional Momentum across Futures Asset Classes (`cs-momentum-multiasset-futures-goyal-2017`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Cross-Sectional and Time-Series Tests of Return Predictability: What Is the Difference? (Amit Goyal, Narasimhan Jegadeesh, 2017). https://doi.org/10.1093/rfs/hhx131
- Found by: openalex (`doi:10.1093/rfs/hhx131`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes cross-sectional (long/short, zero-net) momentum on multiple asset classes, which can be built from futures prices; the CS version is the market-neutral one preferred here. NG=F is removed because it no longer has current data; RB=F (RBOB gasoline) is not added either, to keep the universe to markets with stable history.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only returns/ratios from back-adjusted prices. Require at least 253 sessions of history per market; ignore others. If fewer than 4 markets are valid, hold no positions. Ensure sum of abs weights equals 1.5 after demeaning.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cs-momentum-multiasset-futures-goyal-2017 --match yes` (or `--match no --note "..."`)
