# Hidden-Regime Filter Trend Following on the S&P 500 (`hmm-filter-trend-spy-nguyen-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Exploratory Trend Following under a Hidden Regime Switching Model (Duy Nguyen, 2026). https://doi.org/10.2139/ssrn.7671642
- Found by: ssrn (`doi:10.2139/ssrn.7671642`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes a long/cash trend rule driven by a hidden bull/bear drift filter, which can be approximated with a discrete-time Wonham/HMM filter on SPY daily closes. The soft (randomised) timing is replaced by the classical threshold rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns on the 700-session window. Clip the likelihood-ratio computation for numerical stability (work with the log-likelihood ratio). Start flat; if the function has no position info on the first call, treat it as flat. Return 'no change' when p is between the thresholds.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hmm-filter-trend-spy-nguyen-2026 --match yes` (or `--match no --note "..."`)
