# Fading Overshooting Analyst Target Prices (`target-price-bias-fade-bonini-2010`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Target Price Accuracy in Equity Research (Stefano Bonini, Laura Zanetti, Roberto Bianchini, Antonio Salvi, 2010). https://doi.org/10.1111/j.1468-5957.2010.02209.x
- Found by: openalex (`doi:10.1111/j.1468-5957.2010.02209.x`); text used: open-access PDF (https://air.unimi.it/bitstream/2434/782434/3/Targetpricev16.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper measures how accurate analysts' target prices are on Italian stocks and does not test a trading rule. Any tradable idea would need analyst target prices and recommendations, which no free daily price series provides.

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
      `python -m pipeline review target-price-bias-fade-bonini-2010 --match yes` (or `--match no --note "..."`)
