# Low-Volume Signal Short-Horizon Returns in China A-Shares (`low-volume-signal-ashare-shu-2026`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: Low-Volume Signals and Short-Horizon Stock Returns before and after China's Comprehensive Registration-Based IPO Reform (Penghao Shu, 2026). https://doi.org/10.54254/2754-1169/2026.39766
- Found by: openalex (`doi:10.54254/2754-1169/2026.39766`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a low-volume indicator for Chinese A-share stocks, and the engine has no daily volume data. The universe is also Shanghai/Shenzhen stocks, which are not available.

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
      `python -m pipeline review low-volume-signal-ashare-shu-2026 --match yes` (or `--match no --note "..."`)
