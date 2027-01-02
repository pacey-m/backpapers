# Three-Regime Speculative Bubble Timing of the S&P 500 (`bubble-regimes-brooks-2005`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: A Three‐Regime Model of Speculative Behaviour: Modelling the Evolution of the S&P 500 Composite Index (Chris Brooks, Apostolos Katsaris, 2005). https://doi.org/10.1111/j.1468-0297.2005.01019.x
- Found by: openalex (`doi:10.1111/j.1468-0297.2005.01019.x`); text used: full text (https://centaur.reading.ac.uk/20554/1/20554.pdf), read in memory, references and proofs removed (7,164 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests a market-timing rule on the S&P 500, but its signal comes from a regime-switching model estimated by maximum likelihood on monthly data from 1888, using dividend-based fundamental values, consumer prices and NYSE share volume. The engine cannot supply that history or the dividend and price-index series.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.082, annual vol: None
- Where: Section 5 text: the three-regime trading rule earned 0.66% a month (8.2% annualised), real and before transaction costs, January 1946 to January 2003. Table 2 gives only monthly figures for risk: standard deviation 2.41%, Sharpe ratio 0.2506 (0.2337 after costs). No annualised Sharpe ratio or volatility is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bubble-regimes-brooks-2005 --match yes` (or `--match no --note "..."`)
