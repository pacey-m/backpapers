# One-Month Short-Term Reversal Decile Long-Short (S&P 500) (`one-month-reversal-decile-ls-eom-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Cross-Sectional Momentum and Idiosyncratic Momentum: Different Portfolios, Same Phenomenon (Cheoljun Eom, 2026). https://doi.org/10.2139/ssrn.7766358
- Found by: ssrn (`doi:10.2139/ssrn.7766358#short-term-reversal-r-1-1`); text used: abstract only (no open full text)
- One of several strategies in this paper: Short-term reversal R(-1,-1): Each month-end, rank S&P 500 members by their previous-month return (total, or residual against SPY), buy the bottom decile and short the top decile in equal weights, and hold for one month.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The one-month reversal R(-1,-1) leg can be built from S&P 500 member prices as a monthly long-short decile spread. Its signal differs from the main momentum entry (1-month reversal against 12-2 momentum).

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end return uses the last session of each calendar month in the price window. Skip the first decision if there is no prior month-end close. Weights sum to 0 net, gross 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review one-month-reversal-decile-ls-eom-2026 --match yes` (or `--match no --note "..."`)
