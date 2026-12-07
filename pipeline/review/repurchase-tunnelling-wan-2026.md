# Share Repurchases with Tunnelling Features: Long Non-Tunnelling vs Short Tunnelling Repurchasers (`repurchase-tunnelling-wan-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: Can investors identify managerial tunnelling hidden in share repurchases? (Cheng Wan, 徐德财, 2026). https://doi.org/10.1080/13504851.2026.2769143
- Found by: openalex (`doi:10.1080/13504851.2026.2769143`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The signal sorts firms by share-repurchase announcements and by whether they later announce equity-incentive or employee stock ownership plans. Corporate-event data like this cannot be derived from daily prices, so the strategy is listed for reference only.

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
      `python -m pipeline review repurchase-tunnelling-wan-2026 --match yes` (or `--match no --note "..."`)
