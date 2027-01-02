# Tube Oscillator Intraday Trend Following on EUR/USD and DAX (`tube-oscillator-katic-2024`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Financial market geometry: The tube oscillator (Dragoljub Katic, Stefan Richter, 2024). https://arxiv.org/abs/2407.08036
- Found by: arxiv (`arxiv:2407.08036`); text used: full text (https://arxiv.org/html/2407.08036), read in memory, references and proofs removed (3,965 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal counts line crossings on second-by-second EUR/USD and DAX prices and holds positions for a few minutes. We have no intraday data for currency pairs or the DAX, and daily prices cannot reproduce the signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 4.683, annual return: None, annual vol: None
- Where: Table 2, EUR/USD, 300-second window, multiplier 20, entry/exit thresholds 0.4/0.1, 2019/01 to 2024/05: annualised Sharpe ratio extrapolated from monthly returns (monthly 1.352). Net of the bid-ask spread only.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tube-oscillator-katic-2024 --match yes` (or `--match no --note "..."`)
