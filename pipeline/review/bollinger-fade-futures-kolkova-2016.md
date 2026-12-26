# Bollinger Band Fade Across Ten Futures Markets (`bollinger-fade-futures-kolkova-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Binary Options As A Modern Fenomenon Of Financial Business (Andrea Kolková, Lucie Lenertová, 2016). https://doi.org/10.37335/ijek.v4i1.37
- Found by: openalex (`doi:10.37335/ijek.v4i1.37#bollinger-reversal-on-cross-asset-futures`); text used: open-access PDF (https://ijek.org/index.php/IJEK/article/download/37/34), read in memory, references and proofs removed (2,500 characters)
- One of several strategies in this paper: Bollinger reversal on cross-asset futures: Apply the same daily 20-session, 2-standard-deviation band fade with a 3-session hold to a diversified set of futures (ES=F, ZN=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, HE=F), with equal notional per market, long below the lower band and short above the upper band.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The band-fade signal needs only daily closes, so it can be tested on the listed futures. It differs from the single EUR/USD entry by trading equity, Treasury, energy, metal, grain and livestock markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The rule is stateless: on each call, rebuild the signals for the last three sessions from the price history, so no entry dates are needed. Return the full weight vector on every decision date, not 'no change'. For each market, drop NaN closes before taking the rolling 20-observation mean and std (ddof=0), then align to the last three session dates of the panel; a session with no close for that market gives no signal. If the standard deviation is zero, give no signal. Ten weights of 0.20 must not exceed the gross limit of 2.0 through floating-point error.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bollinger-fade-futures-kolkova-2016 --match yes` (or `--match no --note "..."`)
