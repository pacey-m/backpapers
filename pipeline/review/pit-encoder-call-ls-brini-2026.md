# Earnings-Call Embedding Next-Day Return Decile Long-Short (`pit-encoder-call-ls-brini-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Point-in-Time Encoders for Earnings Calls (Alessio Brini, 2026). https://arxiv.org/abs/2611.14325
- Found by: arxiv (`arxiv:2611.14325`); text used: arXiv HTML (https://arxiv.org/html/2611.14325)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's tradable signal is a ridge forecast built from text embeddings of earnings-call transcripts (Capital IQ via WRDS), plus CRSP and Compustat data, to run a decile long-short on next-day returns. Free daily price series cannot supply the call text or the trained point-in-time encoders.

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
      `python -m pipeline review pit-encoder-call-ls-brini-2026 --match yes` (or `--match no --note "..."`)
