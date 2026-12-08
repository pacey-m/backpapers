# Minimum-CVaR Long-Only Portfolio of S&P 500 Stocks (`cvar-minrisk-sp500-mishra-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Domain-adversarial conditional autoencoders for cross-market factor pricing and CVaR tail-risk allocation: an exploratory study of the NIFTY-50 and S&P 500 (Binod Kumar Mishra, Edeh Michael Onyema, Jasneet Singh Chawla, Hashmat Fida, H. Varun Chand, Kabir Oluwatobi Idowu, Chinyere Francisca Okafor, 2026). https://doi.org/10.1007/s44227-026-00140-0
- Found by: openalex (`doi:10.1007/s44227-026-00140-0`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The deep-learning factor model and diffusion scenario generator cannot be rebuilt from prices alone, but the tradable output is a long-only minimum-CVaR portfolio of S&P 500 stocks. The abstract reports that generated scenarios gave no consistent benefit, so a CVaR optimisation on historical return scenarios is a fair, testable proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy only. Compute returns with pct_change on the 251 trailing closes, then drop any column that has a NaN anywhere in the window. If fewer than 21 stocks are eligible (fewer than 1/0.05 = 20 stocks would make the 5% cap infeasible), return zero weights; this should not occur after warm-up. For the capped-simplex projection, bisect tau on [min(v)-0.05, max(v)] for about 60 iterations so that the sum of clip(v - tau, 0, 0.05) equals 1. Compute CVaR at each iterate as the mean of the 13 largest losses; this matches the Rockafellar-Uryasev value at the optimal a up to the fractional term. If the norm of g is zero, stop. The result must be deterministic: no random initialisation.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cvar-minrisk-sp500-mishra-2026 --match yes` (or `--match no --note "..."`)
