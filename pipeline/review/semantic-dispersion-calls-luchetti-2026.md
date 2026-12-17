# Semantic Dispersion in Earnings Calls Post-Announcement Drift (`semantic-dispersion-calls-luchetti-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Semantic Dispersion in Earnings Conference Calls and Stock Market Reactions (Pierpaolo Luchetti, Roy Cerqueti, 2026). https://arxiv.org/abs/2612.14020
- Found by: arxiv (`arxiv:2612.14020`); text used: arXiv HTML (https://arxiv.org/html/2612.14020)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a sentence-embedding dispersion measure computed from earnings call transcripts with a transformer model, which no free daily price series can approximate.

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
      `python -m pipeline review semantic-dispersion-calls-luchetti-2026 --match yes` (or `--match no --note "..."`)
