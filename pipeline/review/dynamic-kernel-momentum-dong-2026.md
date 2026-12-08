# Dynamic Geometric-Kernel Momentum on S&P 500 Stocks (`dynamic-kernel-momentum-dong-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Revisiting Momentum Through Dynamic Kernel Learning (Feng Dong, Ningxi Zhang, 2026). https://doi.org/10.1111/eufm.70104
- Found by: openalex (`doi:10.1111/eufm.70104`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/eufm.70104)
- Model: claude-opus-5-5
- Decision: replicate. The core idea, a cross-sectional momentum signal built from past monthly returns weighted by a geometric decay whose speed is re-estimated over time, needs only stock prices, so it can be tested on the point-in-time S&P 500 universe. Only the abstract is available, so the estimation details are our own standard choices and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
History needed: 24 month-end prices, about 483-504 sessions. If fewer than 24 month-ends are available, use as many formation months tau as the data allow, but require at least 3 months. If fewer than 3 are available, return no positions. The current decision date counts as the latest month-end. For each tau, use only stocks with complete returns for the 12 lags and the next month, and skip a tau if fewer than 50 stocks qualify. Use NaN-safe Spearman correlation (rank, then Pearson). Decile size = floor(N/10), with a minimum of 1 stock per side. Members that lack full history on the decision date are excluded.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dynamic-kernel-momentum-dong-2026 --match yes` (or `--match no --note "..."`)
