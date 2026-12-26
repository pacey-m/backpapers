# Coskewness Long-Short in Individual Stocks (`coskew-oyedeko-2023`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Moderating Effect of Tactical Asset Allocation on the Risk-Return Relationship in the Nigerian Stock Market (Yusuf Olatunji Oyedeko, Olusola Segun Kolawole, Regina Samson, Olena Voloshyna, 2023). https://doi.org/10.33146/2307-9878-2023-2(100)-83-91
- Found by: openalex (`doi:10.33146/2307-9878-2023-2(100)-83-91`); text used: open-access PDF (https://doi.org/10.33146/2307-9878-2023-2(100)-83-91), read in memory, references and proofs removed (4,989 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's headline tactical-asset-allocation variable is never defined as a trading rule, but its regressions report a positive, significant premium for coskewness risk, which can be computed from daily prices. That idea can be tested as a long-short stock sort, as a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPY is a plain extra ticker: use it only as the market series, exclude it from the ranking and give it zero weight. Compute returns without forward-filling missing prices, and drop any stock with a missing return in the window. If SPY has fewer than 253 closes, or fewer than 50 stocks are eligible, return all-zero weights. The regression can be solved for all stocks at once with numpy.linalg.lstsq on the design matrix [1, r_m, r_m**2]. Break ties by ticker name so the result is deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review coskew-oyedeko-2023 --match yes` (or `--match no --note "..."`)
