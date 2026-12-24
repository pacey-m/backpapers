# VIX-Gated IPO ETF Minus Market Spread (`vix-ipo-cycle-spread-beaulieu-2015`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Firm-specific risk and IPO market cycles (Marie‐Claude Beaulieu, Habiba Mrissa Bouden, 2015). https://doi.org/10.1080/00036846.2015.1047091
- Found by: openalex (`doi:10.1080/00036846.2015.1047091`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/00036846.2015.1047091?needAccess=true)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It says market-wide implied volatility (VIX) leads IPO activity, so I built a VIX-conditioned trade on an IPO ETF hedged against the market. This is a loose proxy and the confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
^VIX is signal only, weight 0. If fewer than 252 VIX observations are available, hold cash. Use month-end closes for the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-ipo-cycle-spread-beaulieu-2015 --match yes` (or `--match no --note "..."`)
