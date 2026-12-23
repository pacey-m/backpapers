# Momentum with Long-Term Reversal Composite (Disagreement Dynamics) (`mom-ltr-composite-disagreement-daniel-2022`)

- Outcome: **failed** on 2026-12-23 (AI-generated, unverified)
- Paper: The Dynamics of Disagreement (Kent Daniel, Alexander Klos, Simon Rottke, 2022). https://doi.org/10.1093/rfs/hhac075
- Found by: openalex (`doi:10.1093/rfs/hhac075`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/article-pdf/36/6/2431/50378737/hhac075.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's belief dynamics bear on momentum (underreaction corrected within about 1 year) and long-term reversal (overreaction persisting about 5 years). Both can be built from S&P 500 price history as a long-short rule, although the short-sale constraint and disagreement measures cannot.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use positional offsets on the price window (the last row is t). Require at least 501 rows. Drop NaN stocks. Decile size = max(1, floor(n/10)).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mom-ltr-composite-disagreement-daniel-2022 --match yes` (or `--match no --note "..."`)
