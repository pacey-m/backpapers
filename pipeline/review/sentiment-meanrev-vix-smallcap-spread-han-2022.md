# Mean-Reverting Sentiment Proxy Trading the Small-minus-Large Spread (`sentiment-meanrev-vix-smallcap-spread-han-2022`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Persistence of investor sentiment and market mispricing (Xiao Han, Nikolaos D. Sakkas, Jo Danbolt, Arman Eshraghi, 2022). https://doi.org/10.1111/fire.12301
- Found by: openalex (`doi:10.1111/fire.12301`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/fire.12301)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes sentiment as mean-reverting after 2001 with predictive power for short-run returns, so I implemented a VIX-based contrarian sentiment proxy that trades a small-minus-large ETF spread.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 252 VIX observations before the first signal. Weights are only changed at weekly decisions. Treat ^VIX as signal-only with weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sentiment-meanrev-vix-smallcap-spread-han-2022 --match yes` (or `--match no --note "..."`)
