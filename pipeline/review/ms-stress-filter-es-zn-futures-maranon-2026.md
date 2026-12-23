# Markov-Switching Stress Filter on Equity and Treasury Futures (`ms-stress-filter-es-zn-futures-maranon-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Persistence, duration and transition dynamics between stability and exchange-rate stress regimes in Bolivia’s parallel dollar market (2024–2026): evidence from an autoregressive Markov-switching model (Walter Manuel Marañon Quiñones, 2026). https://doi.org/10.31235/osf.io/jgcpt_v1
- Found by: openalex (`doi:10.31235/osf.io/jgcpt_v1#stress-probability-filter-on-index-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Stress-probability filter on index futures: The same two-state variance filter applied to ES=F and ZN=F daily returns, flat in each market when its one-day-ahead stress probability is above 0.5, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a two-state variance Markov-switching stress filter that can be approximated from daily returns with a Hamilton filter. Applied to ES=F and ZN=F with a flat-when-stress rule, it is distinct from the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hamilton filter in log-space or with normalised probabilities to avoid underflow. Use the predicted state probabilities at each step: predicted = P_prev*[p_ss, 1-p_ss] mixed with (1-P_prev)*[1-p_cc, p_cc]. Handle NaNs by dropping them. If EM variances are degenerate, stay flat. Treat each market independently; if one is flat the weight is 0 and the cash stays idle.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ms-stress-filter-es-zn-futures-maranon-2026 --match yes` (or `--match no --note "..."`)
