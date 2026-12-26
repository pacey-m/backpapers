# Technology-Beta Sort Across Futures Markets (`techbeta-futures-arfinto-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: A Technology Factor in the Indonesian Cross Section: Sector Return, Beta Compression and the Price of Technology Risk, 2010 to 2025 (Erman Denny Arfinto, 2026). https://doi.org/10.47747/snfmi.v4i1.3843
- Found by: openalex (`doi:10.47747/snfmi.v4i1.3843#technology-beta-sort-across-futures`); text used: open-access PDF (https://journal.jis-institute.org/index.php/snfmi/article/download/3843/2608), read in memory, references and proofs removed (5,248 characters)
- One of several strategies in this paper: Technology-beta sort across futures: Monthly, estimate each future's beta to the Nasdaq-100 minus S&P 500 return spread (NQ=F minus ES=F), controlling for ES=F, over up to 32 months. Go long the low-beta third and short the high-beta third of Treasury, energy, metal, grain, livestock and currency futures (ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F, 6S=F).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's sort on exposure to a technology-minus-market return can be rebuilt from daily futures prices, using the Nasdaq-100 minus S&P 500 spread as the technology factor. It trades Treasury, energy, metal, grain, livestock and currency futures, so it is a different test from a stock-based version, though only a loose proxy of the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by grouping the price history by calendar month and taking the last non-missing value. The earliest month in the window is still valid as a month-end price because its last session is included. Do not forward-fill a month that has no price; its returns are missing. Break ties in beta by the order of the tickers in the instrument list (stable sort). Gross exposure is exactly 2, the engine's limit, so guard against floating-point overshoot (for example multiply weights by 0.999999). Return weight 0 for ES=F and NQ=F.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review techbeta-futures-arfinto-2026 --match yes` (or `--match no --note "..."`)
