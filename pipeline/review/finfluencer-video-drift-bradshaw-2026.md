# Trading on Financial YouTuber Stock Videos (`finfluencer-video-drift-bradshaw-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Financial YouTube Channels and the Capital Markets (Mark T. Bradshaw, Minjae Koo, Meiling Zhao, 2026). https://doi.org/10.1111/1911-3846.70100
- Found by: openalex (`doi:10.1111/1911-3846.70100`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/1911-3846.70100)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's tradable signal is the posting of a stock-analysis video by a financial YouTuber, along with its transcript tone, emotion cues and comments. None of this can be derived from daily price series. The paper is an event study of returns after video postings, so a long-or-short-after-video rule is implied, but the data it needs is unavailable.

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
      `python -m pipeline review finfluencer-video-drift-bradshaw-2026 --match yes` (or `--match no --note "..."`)
