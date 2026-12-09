# Overnight Short ATM Straddle on NIFTY Weekly Options (Ordinary Nights Only) (`overnight-straddle-nifty-angarkhe-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Where Is the Variance Premium Earned? Overnight and Intraday Variance in NIFTY Weekly Options (Ashish Angarkhe, 2026). https://doi.org/10.5281/zenodo.24580202
- Found by: openalex (`doi:10.5281/zenodo.24580202`); text used: open-access PDF (https://zenodo.org/records/24580203/files/Angarkhe_2026_Where_Is_the_Variance_Premium_Earned.pdf), read in memory
- Model: claude-opus-5-5
- Decision: not_replicable. The only trading rule in the paper is selling the at-the-money NIFTY weekly straddle at the close and buying it back at the next open, avoiding weekend and holiday gaps. It needs intraday NIFTY option prices, which no free daily price series provides. The rest of the paper decomposes the variance premium and measures it.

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
      `python -m pipeline review overnight-straddle-nifty-angarkhe-2026 --match yes` (or `--match no --note "..."`)
