# Intelligent Dynamic Portfolio: Bull-Bear Filter with Sector Rotation (`intelligent-dynamic-portfolio-sector-rotation-pan-2011`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: A BASIC THEORY OF INTELLIGENT FINANCE (Heping Pan, 2011). https://doi.org/10.1142/s1793005711001895
- Found by: openalex (`doi:10.1142/s1793005711001895`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a bull-bear cycle model, sector rotation and reactive trend following. A simplified version can be built from sector ETF closes: a market trend filter combined with sector momentum rotation, with every detail filled in as an assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes (last session of each month) for the moving average and the 6-month return. On the first decision dates, skip trading until 10 month-ends of history are available. SPY and SHY are used for the signal and the defensive slot; SPY is never traded, so its weight is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intelligent-dynamic-portfolio-sector-rotation-pan-2011 --match yes` (or `--match no --note "..."`)
