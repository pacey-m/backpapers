# Short-vs-Long Mean Return Gap Reversal Entry on SPY (GAMLSS proxy) (`gamlss-ma-gap-reversal-ozimek-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Performance as a Path: Function-on-Scalar and Scalar-on-Function Regression for Comparing Trading-Strategy Backtest Paths (Krzysztof Ozimek, 2026). https://arxiv.org/abs/2612.13072
- Found by: arxiv (`arxiv:2612.13072`); text used: arXiv PDF (https://arxiv.org/pdf/2612.13072), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly about evaluating strategies, but its Strategy A is a concrete long/flat S&P 500 entry rule driven by a 5-day minus 20-day mean-return gap with a 5-day hold. The pretrained GAMLSS model cannot be refit inside the engine's price window, but its entry probability falls mostly with the gap, so a 'gap below its median' rule is a reasonable low-confidence proxy using only daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Holding-period logic: a position that is renewed at the end of a 5-session period involves no trade, so the engine's entry date does not change. Count sessions elapsed since the entry date (entry = first session SPY is held after the fill). Each multiple of 5 sessions is the end of a holding period: check the signal there and decide whether to stay long or go flat. On any other day while long, return 'no change'. Alternatively, keep an equivalent counter in strategy state, as long as results stay deterministic. Before 520 sessions of ^GSPC history exist (20 for the gap plus 500 for the median), use the median of whatever gap values are available, provided at least 60 exist; with fewer than 60, stay flat. Compute everything from ^GSPC closes on NYSE sessions; ignore missing values by forward-filling ^GSPC at most 1 day. Weight on ^GSPC is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review gamlss-ma-gap-reversal-ozimek-2026 --match yes` (or `--match no --note "..."`)
