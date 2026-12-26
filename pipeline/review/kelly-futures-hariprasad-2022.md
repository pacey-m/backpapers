# Long-Short Fractional Kelly Timing on Cross-Asset Futures (`kelly-futures-hariprasad-2022`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Tactical Asset Allocation in Stock Indices: A Kelly Criterion–Based Approach (B. Hariprasad, Sony Thomas, 2022). https://doi.org/10.3905/jwm.2022.1.184
- Found by: openalex (`doi:10.3905/jwm.2022.1.184#long-short-kelly-timing-on-cross-asset-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Long-short Kelly timing on cross-asset futures: Monthly, size each of a diversified set of futures (ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F, 6A=F) long or short by a capped fractional Kelly ratio (trailing 12-month mean return over variance), splitting capital equally across markets.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A Kelly ratio needs only past returns, so a long-short version on daily futures settlements can be built. It is a loose extension of the paper's idea, known from the abstract only, to a diversified futures universe, and is distinct from a stock-index allocation entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute each market's returns on its own non-missing closes (drop NaNs per column before pct_change; do not forward-fill into zero returns), then take the last 252, which needs at least 253 valid prices. If a market has no price on the decision date, use its latest available data. Drop any non-finite returns. Always return all 11 weights, with 0 for ineligible markets. No further leverage scaling or volatility targeting is applied.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review kelly-futures-hariprasad-2022 --match yes` (or `--match no --note "..."`)
