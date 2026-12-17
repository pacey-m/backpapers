# Equity Index Futures Discount Carry (Cross-Sectional) (`index-futures-carry-spread-peng-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Structural Alpha: A Missing Category in China's Index Enhancement Market — A Three-Layer Attribution Framework for Futures-Based Index Enhancement Products (Wei PENG, 2026). https://doi.org/10.5281/zenodo.24241639
- Found by: openalex (`doi:10.5281/zenodo.24241639`); text used: open-access PDF (https://zenodo.org/records/24453366/files/Structural%20Alpha%20Working%20Paper%20v2%20November%202026.pdf.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a conceptual framework, but its core return source, capturing the futures discount (roll yield) on equity index futures, can be tested with CME equity-index futures roll yields as a proxy. The China IC/IM futures themselves are not available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's roll yield field for each future on the decision date. Weights sum to 0 (net-neutral). Ties: break by the order ES, NQ, RTY, YM. On the first decision with all four values available, trade.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review index-futures-carry-spread-peng-2026 --match yes` (or `--match no --note "..."`)
