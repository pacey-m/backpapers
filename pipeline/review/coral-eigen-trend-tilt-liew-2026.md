# CORAL-style Eigen-Direction Trend Tilt on Market Portfolio (`coral-eigen-trend-tilt-liew-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Trust and Trend: How a Transformer Learns Which Risk Premia to Believe (Jim Liew, Katherine Liew, 2026). https://doi.org/10.2139/ssrn.7855381
- Found by: ssrn (`doi:10.2139/ssrn.7855381`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a market portfolio plus long-short tilts along covariance eigen-directions, weighted by trust in each direction's trend. The transformer cannot be rebuilt from prices, but the abstract's own fixed benchmark (trust premia by the size of their direction, and by trend persistence) can be tested on sector ETFs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Eigenvector sign is arbitrary, so always multiply by sign(m_k). Use at most 504 sessions of history. Skip the tilt (hold SPY only) if there are fewer than 504 sessions or any NaN. t-stat = mean / (std / sqrt(n)) over the last 252 daily returns of r_k. Scaling: pos = tilt clipped at 0, neg = tilt clipped at 0 from above; divide each side to sum to +0.5 and -0.5. If either side sums to 0, use SPY only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review coral-eigen-trend-tilt-liew-2026 --match yes` (or `--match no --note "..."`)
