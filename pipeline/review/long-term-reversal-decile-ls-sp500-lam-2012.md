# Long-Term Overreaction Reversal Decile Long-Short on S&P 500 Stocks (`long-term-reversal-decile-ls-sp500-lam-2012`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: A New Pseudo-Bayesian Model with Implications for Financial Anomalies and Investors’ Behavior (Kin Lam, Taisheng Liu, Wing‐Keung Wong, 2012). https://doi.org/10.1080/15427560.2012.680993
- Found by: openalex (`doi:10.1080/15427560.2012.680993#long-term-overreaction-reversal`); text used: abstract only (no open full text)
- One of several strategies in this paper: Long-term overreaction reversal: S&P 500 members, monthly: rank the return from 500 sessions ago to 250 sessions ago, long the bottom decile and short the top decile, equal weight.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes long-term overreaction (reversal) anomalies; the assigned rule, a decile long-short on the return from 500 to 250 sessions ago among S&P 500 members, is computable from daily closes of the point-in-time index universe.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use positional lookback on the history window (about 700 sessions available). Skip stocks lacking a price at either t-500 or t-250. Decile size = max(1, floor(n*0.1)).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review long-term-reversal-decile-ls-sp500-lam-2012 --match yes` (or `--match no --note "..."`)
