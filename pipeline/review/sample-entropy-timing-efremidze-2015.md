# Sample Entropy Market Timing (UAE equity ETF) (`sample-entropy-timing-efremidze-2015`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Stock Market Timing with Entropy (Levan Efremidze, Darrol J. Stanley, Michael D. Kinsman, 2015). https://doi.org/10.3905/jwm.2015.18.3.057
- Found by: openalex (`doi:10.3905/jwm.2015.18.3.057`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a market-timing rule driven by sample entropy of index returns. That can be computed from daily closes, so I implemented the most standard version on a UAE equity ETF as a proxy for the Dubai index.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy vectorised pairwise distances for SampEn (templates of length 2 and 3 built from the same N-2 starting points, as in standard SampEn). Exclude self-matches. Use log returns. Weekly dates are the last session of each week. If UAE has under about 410 sessions of history at a decision, return weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sample-entropy-timing-efremidze-2015 --match yes` (or `--match no --note "..."`)
