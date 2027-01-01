# Episodic Pivot Gap Breakout on US Stocks (`episodic-pivot-rane-2026`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Legends Versus the Index: A Preregistered Backtest of Famous Traders' Published Rules (Sharven Rane, 2026). https://doi.org/10.5281/zenodo.24966072
- Found by: openalex (`doi:10.5281/zenodo.24966072#episodic-pivot-gap-breakout-on-us-stocks`); text used: full text (https://zenodo.org/records/24966073/files/legends-vs-index.pdf), read in memory, references and proofs removed (7,275 characters)
- One of several strategies in this paper: Episodic Pivot gap breakout on US stocks: Buy US stocks that gap up at least 8% or 10% on heavy early volume when they break the opening-range high, stop at the day's low, sell a third on day 3 and the rest on a close below a 10 or 20-day average.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The Episodic Pivot is a rule the paper states and tests, but it screens a survivorship-free panel of all liquid US common stocks and ADRs on minute bars, with a volume-based entry condition and earnings-filing or news catalysts. The engine has no such universe for intraday trading and no filings or news.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.77, annual return: None, annual vol: None
- Where: Table 2, Episodic Pivot row: Sharpe at 1x costs in discovery (2016 to 2020, against 0.84 for SPY), for the intraday configuration with the best margin at 2x costs. Net cumulative return was +78% at 1x and +20% at 2x costs; these are not annual figures. Validation was not run.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review episodic-pivot-rane-2026 --match yes` (or `--match no --note "..."`)
