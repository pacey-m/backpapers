# Crypto Upside-Shock Reversal (Idiosyncratic Variance) (`upside-shock-reversal-crypto-pan-2026`)

- Outcome: **published** on 2026-12-15 (AI-generated, unverified)
- Paper: Short-sale Constraints and the Return Predictability of Idiosyncratic Variance: Evidence from Crypto Perpetuals (Pan Yiming, Jia Zhai, 2026). https://doi.org/10.2139/ssrn.7783478
- Found by: ssrn (`doi:10.2139/ssrn.7783478`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract implies that large recent upside shocks in crypto coins revert over the following week and that this drives the idiosyncratic-variance effect. This can be tested as a cross-sectional weekly reversal on daily crypto closes, using idiosyncratic variance and shock sizes computed from prices alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop coins with missing prices on the decision date. Use the 60 daily returns ending on the decision date. With fewer than 6 eligible non-BTC coins, hold no positions. Terciles: k = floor(n/3), at least 2. Weights are set from scratch each week.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review upside-shock-reversal-crypto-pan-2026 --match yes` (or `--match no --note "..."`)
