# Dispersion-Gated Value-Minus-Growth ETF Spread (`rd-gated-value-growth-etf-spread-stivers-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Cross-Sectional Return Dispersion and Time Variation in Value and Momentum Premiums (Chris T. Stivers, Licheng Sun, 2010). https://doi.org/10.1017/s0022109010000384
- Found by: openalex (`doi:10.1017/s0022109010000384#dispersion-gated-value-minus-growth-etf-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Dispersion-gated value-minus-growth ETF spread: Monthly: when S&P 500 cross-sectional RD (21-day mean) is above its trailing one-year median, go long IWD (value) and short IWF (growth) at 0.5 each, otherwise stay flat; a price-based proxy for the value premium rising with dispersion.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's finding (high return dispersion is followed by a higher value premium) can be turned into a price-only rule: compute S&P 500 return dispersion and trade IWD minus IWF when it is high. This is a different signal and instrument set from the dispersion-gated momentum entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute RD on the available 273-session window of current members' closes (drop columns with NaNs). Rolling 21-day means of RD give a series of 253 values; use the last 252 (including the current one) for the median. If there is insufficient history, return zero weights. Use the same member set for every day in the window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rd-gated-value-growth-etf-spread-stivers-2010 --match yes` (or `--match no --note "..."`)
