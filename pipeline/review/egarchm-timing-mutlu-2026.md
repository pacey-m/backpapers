# Turkish Equity Timing on the Volatility Risk Premium (EGARCH-in-Mean) (`egarchm-timing-mutlu-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Borsa İstanbul geleneksel, sürdürülebilirlik, katılım ve kurumsal yönetim endekslerinde risk-getiri ilişkisi: EGARCH-M yaklaşımıyla karşılaştırmalı bir analiz (Salih Mutlu, 2026). https://doi.org/10.15295/bmij.v14i5.2886
- Found by: openalex (`doi:10.15295/bmij.v14i5.2886`); text used: open-access PDF (https://www.bmij.org/index.php/1/article/download/2886/2213), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is an econometric study, but its main finding (higher conditional volatility goes with higher expected return in Borsa Istanbul indices) can be turned into a timing rule computable from daily closes. The rule is our own derivation, so the test is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Index the residuals e[1..600]. h[1] = s2, and the recursion yields h[2..601], so h[601] is the forecast made with data through the decision date. The 504 forecasts for the median are sqrt(h[98..601]). Use ddof=1 for s2. If s2 is zero or any close is missing, drop the missing closes first and hold cash if fewer than 601 remain. No randomness or optimisation is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review egarchm-timing-mutlu-2026 --match yes` (or `--match no --note "..."`)
