# Style-Based Earnings Surprise Cross-Predictability (Long-Short) (`style-earnings-surprise-ls-muller-2017`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Economic Links and Cross-Predictability of Stock Returns: Evidence from Characteristic-Based “Styles” (Sebastian Müller, 2017). https://doi.org/10.1093/rof/rfx033
- Found by: openalex (`doi:10.1093/rof/rfx033`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the style-based earnings surprise measure, which needs quarterly earnings announcements, analyst or time-series earnings expectations and accounting characteristics (value, asset growth). Daily prices alone cannot supply these, even approximately.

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
      `python -m pipeline review style-earnings-surprise-ls-muller-2017 --match yes` (or `--match no --note "..."`)
