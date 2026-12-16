# Twitter Sentiment Noise and Next-Quarter Losses, Foreign vs Domestic Stocks (`twitter-sentiment-noise-foreign-akimitsu-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: Where Has the Foreign Signal Gone? Contributor Composition and the Reliability of Social Media Sentiment (Piyush Akimitsu, Ulrich Hounyo, 2026). https://doi.org/10.2139/ssrn.7682885
- Found by: ssrn (`doi:10.2139/ssrn.7682885`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is firm-level Twitter sentiment noise built from a vendor's contributor metrics (repeat-author share, sentiment), which free daily price data cannot provide even approximately.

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
      `python -m pipeline review twitter-sentiment-noise-foreign-akimitsu-2026 --match yes` (or `--match no --note "..."`)
