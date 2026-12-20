# Markov-Switching Regime Probabilities to Split SPY and VIX Futures (`ms-regime-vix-weights-delatorretorres-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Enhancing Portfolio Performance and VIX Futures Trading Timing with Markov-Switching GARCH Models (Oscar Valdemar De la Torre-Torres, Francisco Venegas-Martínez, Ma Isabel Martínez-Torre-Enciso, 2021). https://doi.org/10.3390/math9020185
- Found by: openalex (`doi:10.3390/math9020185`); text used: open-access PDF (https://www.mdpi.com/2227-7390/9/2/185/pdf?version=1611312514), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The core idea is a regime-probability rule that splits capital between the S&P 500 and a volatility-futures long. A simplified two-regime Markov-switching filter on weekly SPY returns can be fitted in numpy, with VIXY standing in for 1-month VIX futures. The GARCH variants, the DIC model choice and the MCMC estimation are approximated.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement the Hamilton filter in numpy with scaled probabilities to avoid underflow. Run EM with the forward-backward smoother for 100 iterations. If fewer than 60 weekly returns are available, hold 100% SPY. If EM yields NaN, fall back to 100% SPY. The transition matrix P[i,j] is the probability of moving from i to j, so the forecast is P^T times the filtered vector. Use weekly returns computed from weekly closes (last session of the week).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ms-regime-vix-weights-delatorretorres-2021 --match yes` (or `--match no --note "..."`)
