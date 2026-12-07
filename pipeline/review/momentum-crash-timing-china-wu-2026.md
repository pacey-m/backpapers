# China Momentum with a Predicted-Crash Exit Overlay (`momentum-crash-timing-china-wu-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: Momentum Crashes in China: Predicting Crash States with Financing Constraints, Retail Flows and Option-Implied Tail Risk (Yushan Wu, 2026). https://doi.org/10.63808/ies.v2i2.343
- Found by: openalex (`doi:10.63808/ies.v2i2.343`); text used: open-access PDF (https://system.wisacad-pub.com/index.php/ies/article/download/343/440), read in memory
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy is a monthly Chinese A-share momentum portfolio that is cut to cash when a crash probability exceeds 30%. That probability comes from 50ETF option skew, a crash-index proxy, margin-financing growth, the DR007 repo rate and small-trade retail flows, and none of these exist as free daily price series. The A-share cross-section is also unavailable, and the 60-month crash labels plus the rolling logit training need more history than the engine's roughly 700-session window.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.73, annual return: 0.102, annual vol: 0.139
- Where: Table 4, 'This paper (Logit M5-based), Risk management (liquidate when p>30%)', 2015-2024: Sharpe 0.73 before costs and 0.64 net of costs; max drawdown -0.206. Raw WML in the same table: Sharpe 0.30 (0.21 net).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-crash-timing-china-wu-2026 --match yes` (or `--match no --note "..."`)
