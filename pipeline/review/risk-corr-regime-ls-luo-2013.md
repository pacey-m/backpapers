# Long/Short Asset Classes by Risk and Correlation Regime (`risk-corr-regime-ls-luo-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Dynamic allocation: extremes, tail dependence, and regime Shifts (Luo, Yin, Sheng Wang, Javed Jussa, 2025). https://doi.org/10.48550/arxiv.2506.12587
- Found by: openalex (`arxiv:2506.12587`); text used: arXiv PDF (https://arxiv.org/pdf/2506.12587), read in memory, references and proofs removed (4,465 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The report maps four risk/correlation regimes to a fixed long/short basket of asset classes, and both the regimes and the baskets can be approximated with daily ETF prices. The regime model is replaced by a simpler rule, so this is a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.02, annual return: 0.162, annual vol: 0.158
- Where: Figure 72 (p. 47), 'Regime portfolio, long/short'. In-sample, with look-ahead bias in the choice of assets per regime (footnote 23), and with the report's own Markov regime model.

## Notes from extraction to coding
Use daily simple returns on the dates where URTH, AGG and GSG all have prices. Run the EWMA recursions over the whole history window passed in (up to about 700 sessions). Update from the first return onward, starting from the 63-return initial value. If fewer than 504 values of the measures are available, return all zero weights. Take the last 504 values after the recursion, including the decision date. GSG is both a traded instrument and a signal input. The first decision needs no special handling.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review risk-corr-regime-ls-luo-2013 --match yes` (or `--match no --note "..."`)
