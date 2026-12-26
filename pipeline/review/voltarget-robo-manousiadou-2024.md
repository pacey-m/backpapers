# 8% Volatility Target on a Robo-Advisor Multi-Asset Portfolio (`voltarget-robo-manousiadou-2024`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Managing Portfolio Volatility Automatically: Insights from Wealth Front Robo-Advisor (MSc International Marketing with Specialization of International Marketing, Bsc Business Administration with Specialization of Accounting & Finance, BSc Psychology, Greece, Anastasia A. Manousiadou, 2024). https://doi.org/10.33140/jibf.02.01.15
- Found by: openalex (`doi:10.33140/jibf.02.01.15`); text used: open-access PDF (http://dx.doi.org/10.33140/jibf.02.01.15), read in memory, references and proofs removed (3,534 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper applies an 8% volatility target to published ETF mixes, which needs only daily ETF closes. It is a risk-scaling scheme with no directional signal, built here on the multi-asset Classic medium-risk portfolio.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.35, annual return: 0.0471, annual vol: 0.0868
- Where: Table 7 (p. 8): Classic portfolio, medium-risk level, 8% Target Volatility Model; annual return is the CAGR. Sample stated as 2010-2024.

## Notes from extraction to coding
Compute returns on the six ETFs' common dates and drop rows with any missing price before taking the last 252 returns. Use ddof=1 for the standard deviation. If volatility is zero or not finite, hold nothing. VTEB starts in August 2015, so the full window is available well before 2018.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review voltarget-robo-manousiadou-2024 --match yes` (or `--match no --note "..."`)
